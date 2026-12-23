"""Services métier du module utilisateurs : hiérarchie, contextes, rattachement et audit."""

from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from structure.models import AffectationStructure, Structure

from .models import (
    AttributionRole,
    Enseignant,
    Etudiant,
    JournalAudit,
    PersonnelAdministratif,
    Role,
    Technicien,
    Utilisateur,
    normaliser_email,
)


ROLES_GESTION = (
    Role.CodeRole.ADMINISTRATEUR,
    Role.CodeRole.CHEF_ETABLISSEMENT,
    Role.CodeRole.CHEF_DEPARTEMENT,
    Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
)

# Matrice stricte de création des profils selon le rôle du responsable (section 7.5)
PROFILS_AUTORISES_PAR_ROLE = {
    Role.CodeRole.ADMINISTRATEUR: [
        Role.CodeRole.ADMINISTRATEUR,
        Role.CodeRole.CHEF_ETABLISSEMENT,
        Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
        Role.CodeRole.CHEF_DEPARTEMENT,
        Role.CodeRole.ENSEIGNANT,
        Role.CodeRole.TECHNICIEN,
        Role.CodeRole.PERSONNEL_ADMINISTRATIF,
        Role.CodeRole.ETUDIANT,
    ],
    Role.CodeRole.CHEF_ETABLISSEMENT: [
        Role.CodeRole.ENSEIGNANT,
        Role.CodeRole.CHEF_DEPARTEMENT,
        Role.CodeRole.TECHNICIEN,
        Role.CodeRole.PERSONNEL_ADMINISTRATIF,
    ],
    Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF: [
        Role.CodeRole.TECHNICIEN,
        Role.CodeRole.PERSONNEL_ADMINISTRATIF,
    ],
    Role.CodeRole.CHEF_DEPARTEMENT: [
        Role.CodeRole.ENSEIGNANT,
        Role.CodeRole.ETUDIANT,
        Role.CodeRole.TECHNICIEN,
    ],
}

FONCTIONS_PAR_DEFAUT = {
    Role.CodeRole.ADMINISTRATEUR: 'Administrateur',
    Role.CodeRole.CHEF_ETABLISSEMENT: "Chef d'établissement",
    Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF: 'Chef de service administratif',
    Role.CodeRole.CHEF_DEPARTEMENT: 'Chef de département',
    Role.CodeRole.ENSEIGNANT: 'Enseignant',
    Role.CodeRole.TECHNICIEN: 'Technicien',
    Role.CodeRole.PERSONNEL_ADMINISTRATIF: 'Personnel administratif',
    Role.CodeRole.ETUDIANT: 'Étudiant',
}


def journaliser_action(acteur, action, cible_type, cible_id='', structure_id=None, details=None):
    """Enregistre une opération sensible dans le journal d'audit."""
    return JournalAudit.objects.create(
        acteur=acteur if (acteur and getattr(acteur, 'is_authenticated', False)) else None,
        action=action,
        cible_type=cible_type,
        cible_id=str(cible_id),
        structure_id=structure_id,
        details=details or {},
    )


def get_affectations_actives_qs(utilisateur):
    """Retourne les affectations structurelles actives et non expirées."""
    maintenant = timezone.now()
    return (
        AffectationStructure.objects.select_related('structure', 'structure__type_structure')
        .filter(
            utilisateur=utilisateur,
            statut=AffectationStructure.StatutAffectation.ACTIVE,
        )
        .filter(Q(date_fin__isnull=True) | Q(date_fin__gt=maintenant))
    )


def get_attributions_actives_valides(utilisateur):
    """Retourne les attributions actives et non expirées sur des affectations valides."""
    return list(utilisateur.get_roles_actifs())


def est_admin_global(utilisateur):
    """Indique si l'utilisateur dispose du rôle Administrateur global actif."""
    if not utilisateur or not utilisateur.is_authenticated:
        return False
    if utilisateur.is_superuser:
        return True
    return utilisateur.has_role(Role.CodeRole.ADMINISTRATEUR)


def get_structures_gerees_par_role(utilisateur, role_code):
    """Retourne None (accès global) ou l'ensemble des IDs de structures gérées pour un rôle."""
    if role_code == Role.CodeRole.ADMINISTRATEUR and est_admin_global(utilisateur):
        return None
    attributions = [
        attr
        for attr in get_attributions_actives_valides(utilisateur)
        if attr.role.code == role_code and attr.affectation_structure_id is not None
    ]
    ids = set()
    for attr in attributions:
        structure = attr.affectation_structure.structure
        if role_code == Role.CodeRole.CHEF_ETABLISSEMENT:
            ids.update(structure.get_descendants_ids())
        elif role_code in {
            Role.CodeRole.CHEF_DEPARTEMENT,
            Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
        }:
            ids.add(structure.pk)
        else:
            ids.add(structure.pk)
    return ids


def get_structures_autorisees_ids(utilisateur, role_code=None):
    """Retourne None pour un admin global ou les IDs de structures actives autorisées."""
    if not utilisateur or not utilisateur.is_authenticated:
        return set()
    if role_code is not None:
        return get_structures_gerees_par_role(utilisateur, role_code)
    if est_admin_global(utilisateur):
        return None
    ids = set()
    for attr in get_attributions_actives_valides(utilisateur):
        if attr.affectation_structure_id is None:
            continue
        structure = attr.affectation_structure.structure
        if attr.role.code == Role.CodeRole.CHEF_ETABLISSEMENT:
            ids.update(structure.get_descendants_ids())
        else:
            ids.add(structure.pk)
    return ids


def get_contextes_utilisateur(utilisateur):
    """Construit la liste des contextes actifs (rôle + structure) et les métadonnées UI."""
    attributions = get_attributions_actives_valides(utilisateur)
    contextes = []
    roles_presents = set()
    structures_par_role = {}
    role_libelles = {}

    if utilisateur.is_superuser and not any(
        a.role.code == Role.CodeRole.ADMINISTRATEUR for a in attributions
    ):
        contextes.append({
            'key': f'{Role.CodeRole.ADMINISTRATEUR}:global',
            'role_code': Role.CodeRole.ADMINISTRATEUR,
            'role_libelle': 'Administrateur',
            'structure_id': None,
            'structure_nom': 'Toutes les structures',
            'structure_type': 'Global',
            'affectation_id': None,
            'fonction': 'Super-administrateur',
            'is_global': True,
        })
        roles_presents.add(Role.CodeRole.ADMINISTRATEUR)
        role_libelles[Role.CodeRole.ADMINISTRATEUR] = 'Administrateur'
        structures_par_role[Role.CodeRole.ADMINISTRATEUR] = []

    for attr in attributions:
        role_code = attr.role.code
        role_libelle = attr.role.libelle
        roles_presents.add(role_code)
        role_libelles[role_code] = role_libelle
        structures_par_role.setdefault(role_code, [])

        if attr.affectation_structure_id is None:
            contextes.append({
                'key': f'{role_code}:global',
                'role_code': role_code,
                'role_libelle': role_libelle,
                'structure_id': None,
                'structure_nom': 'Toutes les structures',
                'structure_type': 'Global',
                'affectation_id': None,
                'fonction': 'Administrateur',
                'is_global': True,
            })
        else:
            structure = attr.affectation_structure.structure
            contextes.append({
                'key': f'{role_code}:{structure.pk}:{attr.affectation_structure_id}',
                'role_code': role_code,
                'role_libelle': role_libelle,
                'structure_id': structure.pk,
                'structure_nom': structure.nom,
                'structure_type': structure.type_structure.libelle,
                'affectation_id': attr.affectation_structure_id,
                'fonction': attr.affectation_structure.fonction,
                'is_global': False,
            })
            if not any(s['id'] == structure.pk for s in structures_par_role[role_code]):
                structures_par_role[role_code].append({
                    'id': structure.pk,
                    'nom': structure.nom,
                    'type': structure.type_structure.libelle,
                })

    # Cas 1 : un seul rôle (même dans plusieurs structures) -> pas besoin d'obliger le choix
    # Cas 2/3 : plusieurs rôles distincts -> sélecteur de contexte requis
    selection_requise = len(roles_presents) > 1

    roles_resumes = [
        {
            'code': code,
            'libelle': role_libelles[code],
            'structures': structures_par_role.get(code, []),
        }
        for code in sorted(roles_presents)
    ]

    return {
        'contextes': contextes,
        'roles': roles_resumes,
        'selection_requise': selection_requise,
        'contexte_par_defaut': contextes[0] if contextes else None,
    }


def resoudre_contexte_actif(request):
    """Valide côté serveur les en-têtes X-Active-Role / X-Active-Structure."""
    utilisateur = request.user
    role_header = (request.headers.get('X-Active-Role') or '').strip()
    structure_header = (request.headers.get('X-Active-Structure') or '').strip()

    structure_id = None
    if structure_header and structure_header.lower() not in {'all', 'null', 'none', 'global'}:
        try:
            structure_id = int(structure_header)
        except ValueError as exc:
            raise PermissionDenied('Identifiant de structure de contexte invalide.') from exc

    info = get_contextes_utilisateur(utilisateur)
    contextes = info['contextes']

    if role_header:
        if role_header == Role.CodeRole.ADMINISTRATEUR and est_admin_global(utilisateur):
            return {
                'role_code': Role.CodeRole.ADMINISTRATEUR,
                'structure_id': structure_id,
                'structures_scope_ids': None,
                'is_global': True,
            }
        matching = [
            ctx
            for ctx in contextes
            if ctx['role_code'] == role_header
            and (structure_id is None or ctx['structure_id'] == structure_id)
        ]
        if not matching:
            raise PermissionDenied(
                "Contexte actif non autorisé ou expiré pour cet utilisateur."
            )
        if structure_id is not None:
            scope = (
                Structure.objects.get(pk=structure_id).get_descendants_ids()
                if role_header == Role.CodeRole.CHEF_ETABLISSEMENT
                else {structure_id}
            )
        else:
            scope = get_structures_gerees_par_role(utilisateur, role_header)
        return {
            'role_code': role_header,
            'structure_id': structure_id,
            'structures_scope_ids': scope,
            'is_global': False,
        }

    # Sans en-tête explicite, valider structure_id si fourni
    if structure_id is not None:
        scope_global = get_structures_autorisees_ids(utilisateur)
        if scope_global is not None and structure_id not in scope_global:
            raise PermissionDenied(
                "Vous n'êtes pas autorisé à accéder à cette structure."
            )

    defaut = info['contexte_par_defaut']
    if not defaut:
        return {
            'role_code': None,
            'structure_id': None,
            'structures_scope_ids': set(),
            'is_global': False,
        }

    role_code = defaut['role_code']
    scope = get_structures_gerees_par_role(utilisateur, role_code)
    return {
        'role_code': role_code,
        'structure_id': structure_id,
        'structures_scope_ids': scope,
        'is_global': role_code == Role.CodeRole.ADMINISTRATEUR and est_admin_global(utilisateur),
    }


def get_profils_et_structures_autorises(acteur):
    """Retourne les rôles créables et structures autorisées selon les responsabilités actives."""
    if est_admin_global(acteur):
        roles_codes = PROFILS_AUTORISES_PAR_ROLE[Role.CodeRole.ADMINISTRATEUR]
        structures = Structure.objects.select_related('type_structure', 'parent').filter(
            statut=Structure.StatutStructure.ACTIVE
        )
        roles_qs = Role.objects.filter(code__in=roles_codes)
        return {
            'roles_autorises': [
                {'code': r.code, 'libelle': r.libelle, 'est_global': r.est_global}
                for r in roles_qs
            ],
            'structures_autorisees': [
                {
                    'id': s.pk,
                    'nom': s.nom,
                    'type': s.type_structure.libelle,
                    'parent_id': s.parent_id,
                }
                for s in structures
            ],
            'par_role_acteur': {
                Role.CodeRole.ADMINISTRATEUR: {
                    'profils': list(roles_codes),
                    'structures_ids': None,
                }
            },
        }

    par_role_acteur = {}
    roles_union = set()
    structures_ids_union = set()

    for role_gestion in (
        Role.CodeRole.CHEF_ETABLISSEMENT,
        Role.CodeRole.CHEF_DEPARTEMENT,
        Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
    ):
        ids = get_structures_gerees_par_role(acteur, role_gestion)
        if ids:
            profils = PROFILS_AUTORISES_PAR_ROLE[role_gestion]
            par_role_acteur[role_gestion] = {
                'profils': list(profils),
                'structures_ids': sorted(ids),
            }
            roles_union.update(profils)
            structures_ids_union.update(ids)

    roles_qs = Role.objects.filter(code__in=roles_union)
    structures_qs = Structure.objects.select_related('type_structure', 'parent').filter(
        pk__in=structures_ids_union,
        statut=Structure.StatutStructure.ACTIVE,
    )
    return {
        'roles_autorises': [
            {'code': r.code, 'libelle': r.libelle, 'est_global': r.est_global}
            for r in roles_qs
        ],
        'structures_autorisees': [
            {
                'id': s.pk,
                'nom': s.nom,
                'type': s.type_structure.libelle,
                'parent_id': s.parent_id,
            }
            for s in structures_qs
        ],
        'par_role_acteur': par_role_acteur,
    }


def verifier_droit_creation_et_rattachement(acteur, role_code, structure):
    """Vérifie strictement côté backend que l'acteur peut créer/rattacher ce rôle dans cette structure."""
    if est_admin_global(acteur):
        return True

    if role_code == Role.CodeRole.ADMINISTRATEUR:
        raise PermissionDenied("Seul un administrateur peut attribuer le rôle Administrateur.")

    if structure is None:
        raise ValidationError('Une structure cible est obligatoire pour ce rôle.')

    for role_gestion in (
        Role.CodeRole.CHEF_ETABLISSEMENT,
        Role.CodeRole.CHEF_DEPARTEMENT,
        Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
    ):
        profils_autorises = PROFILS_AUTORISES_PAR_ROLE[role_gestion]
        if role_code not in profils_autorises:
            continue
        structures_gerees = get_structures_gerees_par_role(acteur, role_gestion)
        if structures_gerees and structure.pk in structures_gerees:
            return role_gestion

    raise PermissionDenied(
        "Vous n'êtes pas autorisé à créer ou rattacher ce profil dans cette structure."
    )


def masquer_identite(utilisateur):
    """Masque nom et prénom pour éviter toute exposition de données personnelles."""
    def _masquer(mot):
        mot = (mot or '').strip()
        if not mot:
            return ''
        if len(mot) <= 2:
            return mot[0] + '*'
        return mot[0] + '*' * min(len(mot) - 1, 4)

    return f'{_masquer(utilisateur.prenom)} {_masquer(utilisateur.nom)}'.strip()


def verifier_identite_utilisateur(utilisateur, nom='', prenom='', matricule=''):
    """Vérifie l'identité avant le rattachement d'un compte existant à une nouvelle structure."""
    matricule_saisi = (matricule or '').strip().lower()
    if matricule_saisi:
        matricules = []
        for related in (
            'profil_etudiant',
            'profil_enseignant',
            'profil_personnel',
        ):
            profil = getattr(utilisateur, related, None)
            if profil and profil.matricule:
                matricules.append(profil.matricule.strip().lower())
        if matricule_saisi in matricules:
            return True

    nom_saisi = (nom or '').strip().lower()
    prenom_saisi = (prenom or '').strip().lower()
    if (
        nom_saisi
        and prenom_saisi
        and nom_saisi == utilisateur.nom.strip().lower()
        and prenom_saisi == utilisateur.prenom.strip().lower()
    ):
        return True

    return False


def _assurer_profil_specialise(utilisateur, role_code, details_profil):
    """Crée le profil spécialisé manquant selon le rôle sans dupliquer l'existant."""
    if role_code == Role.CodeRole.ETUDIANT:
        matricule = (details_profil.get('matricule') or '').strip()
        niveau = (details_profil.get('niveau') or '').strip()
        if not hasattr(utilisateur, 'profil_etudiant'):
            if not matricule or not niveau:
                raise ValidationError(
                    'Les champs matricule et niveau sont requis pour le profil étudiant.'
                )
            Etudiant.objects.create(
                utilisateur=utilisateur,
                matricule=matricule,
                niveau=niveau,
            )
    elif role_code == Role.CodeRole.ENSEIGNANT:
        matricule = (details_profil.get('matricule') or '').strip()
        grade = (details_profil.get('grade') or '').strip()
        if not hasattr(utilisateur, 'profil_enseignant'):
            if not matricule or not grade:
                raise ValidationError(
                    'Les champs matricule et grade sont requis pour le profil enseignant.'
                )
            Enseignant.objects.create(
                utilisateur=utilisateur,
                matricule=matricule,
                grade=grade,
            )
    elif role_code == Role.CodeRole.PERSONNEL_ADMINISTRATIF:
        matricule = (details_profil.get('matricule') or '').strip()
        poste = (details_profil.get('poste') or '').strip()
        if not hasattr(utilisateur, 'profil_personnel'):
            if not matricule or not poste:
                raise ValidationError(
                    'Les champs matricule et poste sont requis pour le profil personnel administratif.'
                )
            PersonnelAdministratif.objects.create(
                utilisateur=utilisateur,
                matricule=matricule,
                poste=poste,
            )
    elif role_code == Role.CodeRole.TECHNICIEN:
        specialite = (details_profil.get('specialite') or '').strip()
        competences = (details_profil.get('competences') or '').strip()
        if not hasattr(utilisateur, 'profil_technicien'):
            if not specialite:
                raise ValidationError(
                    'Le champ spécialité est requis pour le profil technicien.'
                )
            technicien = Technicien.objects.create(
                utilisateur=utilisateur,
                specialite=specialite,
                competences=competences,
            )
            categories_ids = details_profil.get('categories_competences') or []
            if categories_ids:
                technicien.categories_competences.set(categories_ids)


def _creer_affectation_et_role(acteur, utilisateur, structure, role, fonction, date_fin=None):
    """Crée une affectation structurelle indépendante et lui associe le rôle demandé."""
    affectation, creee = AffectationStructure.objects.get_or_create(
        utilisateur=utilisateur,
        structure=structure,
        fonction=fonction,
        statut=AffectationStructure.StatutAffectation.ACTIVE,
        defaults={
            'date_fin': date_fin,
            'cree_par': acteur,
        },
    )
    if not creee:
        # Vérifier que le rôle n'est pas déjà actif sur cette même affectation
        if AttributionRole.objects.filter(
            affectation_structure=affectation,
            role=role,
            statut=AttributionRole.StatutAttribution.ACTIF,
        ).exists():
            raise ValidationError(
                'Cet utilisateur possède déjà ce rôle actif dans cette structure et cette fonction.'
            )

    attribution = AttributionRole(
        utilisateur=utilisateur,
        affectation_structure=affectation,
        role=role,
        date_fin=date_fin,
        statut=AttributionRole.StatutAttribution.ACTIF,
    )
    attribution.full_clean()
    attribution.save()
    return affectation, attribution


def creer_compte_avec_affectation(acteur, donnees):
    """Crée un compte unique, son profil spécialisé, son affectation et son rôle en transaction."""
    email = normaliser_email(donnees.get('email'))
    if not email:
        raise ValidationError("L'adresse e-mail est obligatoire.")
    if Utilisateur.objects.filter(email__iexact=email).exists():
        raise ValidationError(
            "Un compte existe déjà avec cette adresse e-mail. Utilisez le rattachement d'un utilisateur existant."
        )

    role_code = (donnees.get('role_code') or '').strip()
    try:
        role = Role.objects.get(code=role_code)
    except Role.DoesNotExist as exc:
        raise ValidationError('Rôle invalide ou inexistant.') from exc

    structure = None
    structure_id = donnees.get('structure_id')
    if not role.est_global:
        if not structure_id:
            raise ValidationError('Une structure est obligatoire pour ce rôle.')
        try:
            structure = Structure.objects.get(
                pk=structure_id,
                statut=Structure.StatutStructure.ACTIVE,
            )
        except Structure.DoesNotExist as exc:
            raise ValidationError('Structure cible introuvable ou archivée.') from exc

    role_acteur_utilise = verifier_droit_creation_et_rattachement(acteur, role_code, structure)

    nom = (donnees.get('nom') or '').strip()
    prenom = (donnees.get('prenom') or '').strip()
    password = donnees.get('password') or ''
    if not nom or not prenom or len(password) < 8:
        raise ValidationError(
            'Nom, prénom et mot de passe (minimum 8 caractères) sont obligatoires.'
        )

    fonction = (donnees.get('fonction') or FONCTIONS_PAR_DEFAUT.get(role_code, role.libelle)).strip()
    date_fin = donnees.get('date_fin')
    details_profil = donnees.get('profil') or {}

    with transaction.atomic():
        utilisateur = Utilisateur.objects.create_user(
            email=email,
            password=password,
            nom=nom,
            prenom=prenom,
            telephone=(donnees.get('telephone') or '').strip(),
        )
        _assurer_profil_specialise(utilisateur, role_code, details_profil)

        affectations_creees = []
        attributions_creees = []

        if role.est_global:
            attribution = AttributionRole(
                utilisateur=utilisateur,
                affectation_structure=None,
                role=role,
                date_fin=date_fin,
                statut=AttributionRole.StatutAttribution.ACTIF,
            )
            attribution.full_clean()
            attribution.save()
            attributions_creees.append(attribution)
        else:
            aff, attr = _creer_affectation_et_role(
                acteur, utilisateur, structure, role, fonction, date_fin=date_fin
            )
            affectations_creees.append(aff)
            attributions_creees.append(attr)

            # Règle métier section 7.4 : un enseignant créé par un chef de département
            # est aussi rattaché à l'établissement parent lorsque celui-ci existe.
            if (
                role_acteur_utilise == Role.CodeRole.CHEF_DEPARTEMENT
                and role_code == Role.CodeRole.ENSEIGNANT
                and structure.parent_id
            ):
                aff_parent, attr_parent = _creer_affectation_et_role(
                    acteur,
                    utilisateur,
                    structure.parent,
                    role,
                    'Enseignant',
                    date_fin=date_fin,
                )
                affectations_creees.append(aff_parent)
                attributions_creees.append(attr_parent)

        journaliser_action(
            acteur=acteur,
            action='creation_compte',
            cible_type='Utilisateur',
            cible_id=utilisateur.pk,
            structure_id=structure.pk if structure else None,
            details={
                'email': utilisateur.email,
                'role_code': role_code,
                'affectations_ids': [a.pk for a in affectations_creees],
            },
        )

    return utilisateur, affectations_creees, attributions_creees


def rattacher_utilisateur_existant(acteur, donnees):
    """Rattache un utilisateur déjà existant à une nouvelle structure sans créer de doublon."""
    email = normaliser_email(donnees.get('email'))
    if not email:
        raise ValidationError("L'adresse e-mail est obligatoire.")
    try:
        utilisateur = Utilisateur.objects.get(email__iexact=email)
    except Utilisateur.DoesNotExist as exc:
        raise ValidationError('Aucun compte trouvé avec cette adresse e-mail.') from exc

    role_code = (donnees.get('role_code') or '').strip()
    try:
        role = Role.objects.get(code=role_code)
    except Role.DoesNotExist as exc:
        raise ValidationError('Rôle invalide ou inexistant.') from exc

    structure = None
    if not role.est_global:
        structure_id = donnees.get('structure_id')
        if not structure_id:
            raise ValidationError('Une structure cible est obligatoire.')
        try:
            structure = Structure.objects.get(
                pk=structure_id,
                statut=Structure.StatutStructure.ACTIVE,
            )
        except Structure.DoesNotExist as exc:
            raise ValidationError('Structure cible introuvable ou archivée.') from exc

    verifier_droit_creation_et_rattachement(acteur, role_code, structure)

    # Vérification d'identité obligatoire avant rattachement (sauf admin global)
    if not est_admin_global(acteur):
        identite_ok = verifier_identite_utilisateur(
            utilisateur,
            nom=donnees.get('confirmation_nom', ''),
            prenom=donnees.get('confirmation_prenom', ''),
            matricule=donnees.get('confirmation_matricule', ''),
        )
        if not identite_ok:
            raise PermissionDenied(
                "Vérification d'identité échouée : renseignez le nom et prénom exacts ou le matricule."
            )

    fonction = (donnees.get('fonction') or FONCTIONS_PAR_DEFAUT.get(role_code, role.libelle)).strip()
    date_fin = donnees.get('date_fin')
    details_profil = donnees.get('profil') or {}

    with transaction.atomic():
        _assurer_profil_specialise(utilisateur, role_code, details_profil)

        if role.est_global:
            if AttributionRole.objects.filter(
                utilisateur=utilisateur,
                role=role,
                affectation_structure__isnull=True,
                statut=AttributionRole.StatutAttribution.ACTIF,
            ).exists():
                raise ValidationError('Cet utilisateur possède déjà ce rôle global actif.')
            attribution = AttributionRole.objects.create(
                utilisateur=utilisateur,
                affectation_structure=None,
                role=role,
                date_fin=date_fin,
                statut=AttributionRole.StatutAttribution.ACTIF,
            )
            affectation = None
        else:
            affectation, attribution = _creer_affectation_et_role(
                acteur, utilisateur, structure, role, fonction, date_fin=date_fin
            )

        journaliser_action(
            acteur=acteur,
            action='rattachement_utilisateur',
            cible_type='Utilisateur',
            cible_id=utilisateur.pk,
            structure_id=structure.pk if structure else None,
            details={
                'role_code': role_code,
                'affectation_id': affectation.pk if affectation else None,
                'fonction': fonction,
            },
        )

    return utilisateur, affectation, attribution
