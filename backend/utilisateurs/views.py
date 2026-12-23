"""Vues API DRF du module utilisateurs : auth, hiérarchie, rattachement, contextes et dashboards."""

from django.contrib.auth import authenticate, login, logout
from django.db.models import Count
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from signalements.models import DemandeAcquisition, Panne
from structure.models import AffectationStructure, Equipement, Local, Structure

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
from .permissions import EstAdministrateur, EstCompteActif, EstResponsable
from .serializers import (
    AttributionRoleSerializer,
    CreationCompteAvecAffectationSerializer,
    EnseignantSerializer,
    EtudiantSerializer,
    JournalAuditSerializer,
    LoginSerializer,
    PersonnelAdministratifSerializer,
    RattachementUtilisateurSerializer,
    RechercheUtilisateurExistantSerializer,
    RoleSerializer,
    TechnicienSerializer,
    UtilisateurSerializer,
)
from .services import (
    creer_compte_avec_affectation,
    est_admin_global,
    get_contextes_utilisateur,
    get_profils_et_structures_autorises,
    get_structures_autorisees_ids,
    journaliser_action,
    masquer_identite,
    rattacher_utilisateur_existant,
    resoudre_contexte_actif,
)


@api_view(['GET'])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def csrf_cookie_view(request):
    """Définit le cookie CSRF pour les requêtes SPA authentifiées par session."""
    return Response({'csrfToken': get_token(request)})


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """Authentifie un utilisateur actif via e-mail normalisé et mot de passe."""
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    email = normaliser_email(serializer.validated_data['email'])
    password = serializer.validated_data['password']

    utilisateur = authenticate(request, username=email, password=password)
    if utilisateur is None:
        return Response(
            {'detail': 'Adresse e-mail ou mot de passe incorrect.'},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    if not utilisateur.is_active or utilisateur.statut != Utilisateur.StatutCompte.ACTIF:
        return Response(
            {'detail': 'Ce compte est inactif, bloqué ou restreint.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    login(request, utilisateur)
    journaliser_action(
        acteur=utilisateur,
        action='connexion',
        cible_type='Utilisateur',
        cible_id=utilisateur.pk,
    )
    return Response({
        'utilisateur': UtilisateurSerializer(utilisateur).data,
        'contextes': get_contextes_utilisateur(utilisateur),
    })


@api_view(['POST'])
@permission_classes([EstCompteActif])
def logout_view(request):
    """Déconnecte proprement la session Django courante."""
    journaliser_action(
        acteur=request.user,
        action='deconnexion',
        cible_type='Utilisateur',
        cible_id=request.user.pk,
    )
    logout(request)
    return Response({'detail': 'Déconnexion réussie.'})


@api_view(['GET'])
@permission_classes([EstCompteActif])
def dashboard_view(request):
    """Retourne les données agrégées adaptées au contexte actif vérifié côté serveur."""
    contexte = resoudre_contexte_actif(request)
    role_code = contexte['role_code']
    scope_ids = contexte['structures_scope_ids']
    is_global = contexte['is_global']

    filtre_structure_raw = request.query_params.get('structure_id')
    if filtre_structure_raw:
        try:
            filtre_structure_id = int(filtre_structure_raw)
        except ValueError as exc:
            raise PermissionDenied('Paramètre structure_id invalide.') from exc
        if scope_ids is not None and filtre_structure_id not in scope_ids:
            raise PermissionDenied(
                "Accès refusé aux données d'une structure hors de votre périmètre."
            )
        scope_ids = {filtre_structure_id}

    pannes_qs = Panne.objects.select_related(
        'equipement',
        'equipement__local',
        'equipement__local__structure',
        'categorie',
    )
    if is_global and scope_ids is None:
        pass
    elif role_code in {
        Role.CodeRole.CHEF_ETABLISSEMENT,
        Role.CodeRole.CHEF_DEPARTEMENT,
        Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
    }:
        pannes_qs = pannes_qs.filter(equipement__local__structure_id__in=scope_ids or set())
    elif role_code == Role.CodeRole.TECHNICIEN and hasattr(request.user, 'profil_technicien'):
        pannes_qs = pannes_qs.filter(affectations__technicien=request.user.profil_technicien).distinct()
    else:
        pannes_qs = pannes_qs.filter(declarant=request.user)

    par_statut = dict(
        pannes_qs.values_list('statut').annotate(total=Count('id'))
    )

    stats = {
        'total_pannes': pannes_qs.count(),
        'en_attente': par_statut.get(Panne.StatutPanne.EN_ATTENTE, 0),
        'en_cours': par_statut.get(Panne.StatutPanne.EN_COURS, 0)
        + par_statut.get(Panne.StatutPanne.AFFECTEE, 0),
        'resolues': par_statut.get(Panne.StatutPanne.RESOLUE, 0)
        + par_statut.get(Panne.StatutPanne.CLOTUREE, 0),
        'en_arret_ou_refusees': par_statut.get(Panne.StatutPanne.EN_ARRET, 0)
        + par_statut.get(Panne.StatutPanne.REFUSEE, 0),
    }

    if is_global and scope_ids is None:
        stats.update({
            'total_utilisateurs': Utilisateur.objects.count(),
            'total_structures': Structure.objects.filter(
                statut=Structure.StatutStructure.ACTIVE
            ).count(),
            'total_locaux': Local.objects.filter(statut=Local.StatutLocal.ACTIF).count(),
            'total_equipements': Equipement.objects.count(),
            'demandes_en_attente': DemandeAcquisition.objects.filter(
                statut=DemandeAcquisition.StatutDemande.EN_ATTENTE
            ).count(),
        })
    elif role_code in {
        Role.CodeRole.CHEF_ETABLISSEMENT,
        Role.CodeRole.CHEF_DEPARTEMENT,
        Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
    }:
        cible_ids = scope_ids or set()
        stats.update({
            'total_membres': Utilisateur.objects.filter(
                affectations_structures__structure_id__in=cible_ids,
                affectations_structures__statut=AffectationStructure.StatutAffectation.ACTIVE,
            ).distinct().count(),
            'total_locaux': Local.objects.filter(
                structure_id__in=cible_ids,
                statut=Local.StatutLocal.ACTIF,
            ).count(),
            'total_equipements': Equipement.objects.filter(
                local__structure_id__in=cible_ids
            ).count(),
            'demandes_en_attente': DemandeAcquisition.objects.filter(
                panne__equipement__local__structure_id__in=cible_ids,
                statut=DemandeAcquisition.StatutDemande.EN_ATTENTE,
            ).count(),
        })

    pannes_recentes = [
        {
            'id': p.pk,
            'reference': p.reference,
            'equipement': p.equipement.designation,
            'local': p.equipement.local.nom,
            'structure_id': p.equipement.local.structure_id,
            'structure_nom': p.equipement.local.structure.nom,
            'categorie': p.categorie.libelle,
            'priorite': p.priorite,
            'statut': p.statut,
            'date_signalement': p.date_signalement,
        }
        for p in pannes_qs.order_by('-date_signalement')[:10]
    ]

    return Response({
        'contexte_actif': contexte,
        'stats': stats,
        'pannes_recentes': pannes_recentes,
    })


class UtilisateurViewSet(viewsets.ModelViewSet):
    """Point d'entrée REST pour la gestion hiérarchique des utilisateurs."""

    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    permission_classes = [EstResponsable]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if est_admin_global(user):
            return queryset
        structures_ids = get_structures_autorisees_ids(user)
        if not structures_ids:
            return queryset.filter(pk=user.pk)
        return queryset.filter(
            affectations_structures__structure_id__in=structures_ids,
            affectations_structures__statut=AffectationStructure.StatutAffectation.ACTIVE,
        ).distinct()

    @action(detail=False, methods=['get'], permission_classes=[EstCompteActif])
    def me(self, request):
        """Retourne le profil de l'utilisateur authentifié."""
        return Response(self.get_serializer(request.user).data)

    @action(
        detail=False,
        methods=['get'],
        url_path='me/contextes',
        permission_classes=[EstCompteActif],
    )
    def mes_contextes(self, request):
        """Retourne les rôles/structures actifs et indique si un sélecteur est requis."""
        return Response(get_contextes_utilisateur(request.user))

    @action(
        detail=False,
        methods=['get'],
        url_path='profils-autorises',
        permission_classes=[EstResponsable],
    )
    def profils_autorises(self, request):
        """Retourne dynamiquement les profils créables et structures gérées par le responsable."""
        return Response(get_profils_et_structures_autorises(request.user))

    @action(
        detail=False,
        methods=['post'],
        url_path='rechercher-existant',
        permission_classes=[EstResponsable],
    )
    def rechercher_existant(self, request):
        """Vérifie si un compte existe par e-mail sans exposer de données personnelles."""
        serializer = RechercheUtilisateurExistantSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = normaliser_email(serializer.validated_data['email'])
        utilisateur = Utilisateur.objects.filter(email__iexact=email).first()
        if not utilisateur:
            return Response({'existe': False})
        payload = {
            'existe': True,
            'identite_masquee': masquer_identite(utilisateur),
            'confirmation_requise': True,
        }
        if est_admin_global(request.user):
            payload['email'] = utilisateur.email
            payload['nom'] = utilisateur.nom
            payload['prenom'] = utilisateur.prenom
        return Response(payload)

    @action(
        detail=False,
        methods=['post'],
        url_path='creer-avec-affectation',
        permission_classes=[EstResponsable],
    )
    def creer_avec_affectation(self, request):
        """Crée transactionnellement un compte, son profil, son affectation et son rôle."""
        serializer = CreationCompteAvecAffectationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        utilisateur, affectations, attributions = creer_compte_avec_affectation(
            request.user, serializer.validated_data
        )
        return Response(
            {
                'utilisateur': UtilisateurSerializer(utilisateur).data,
                'affectations_ids': [a.pk for a in affectations],
                'attributions_ids': [a.pk for a in attributions],
            },
            status=status.HTTP_201_CREATED,
        )

    @action(
        detail=False,
        methods=['post'],
        url_path='rattacher',
        permission_classes=[EstResponsable],
    )
    def rattacher(self, request):
        """Rattache un utilisateur déjà existant à une nouvelle structure sans dupliquer le compte."""
        serializer = RattachementUtilisateurSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        utilisateur, affectation, attribution = rattacher_utilisateur_existant(
            request.user, serializer.validated_data
        )
        return Response(
            {
                'utilisateur_id': utilisateur.pk,
                'affectation_id': affectation.pk if affectation else None,
                'attribution_id': attribution.pk,
                'detail': 'Utilisateur rattaché avec succès sans création de nouveau compte.',
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=['post'], permission_classes=[EstAdministrateur])
    def desactiver(self, request, pk=None):
        utilisateur = self.get_object()
        utilisateur.desactiver_compte()
        journaliser_action(
            acteur=request.user,
            action='desactivation_compte',
            cible_type='Utilisateur',
            cible_id=utilisateur.pk,
        )
        return Response(self.get_serializer(utilisateur).data)

    @action(detail=True, methods=['post'], permission_classes=[EstResponsable])
    def bloquer(self, request, pk=None):
        utilisateur = self.get_object()
        utilisateur.statut = Utilisateur.StatutCompte.BLOQUE
        utilisateur.is_active = False
        utilisateur.save(update_fields=['statut', 'is_active', 'date_modification'])
        journaliser_action(
            acteur=request.user,
            action='blocage_compte',
            cible_type='Utilisateur',
            cible_id=utilisateur.pk,
        )
        return Response(self.get_serializer(utilisateur).data)

    @action(detail=True, methods=['post'], permission_classes=[EstAdministrateur])
    def reactiver(self, request, pk=None):
        utilisateur = self.get_object()
        utilisateur.statut = Utilisateur.StatutCompte.ACTIF
        utilisateur.is_active = True
        utilisateur.save(update_fields=['statut', 'is_active', 'date_modification'])
        journaliser_action(
            acteur=request.user,
            action='reactivation_compte',
            cible_type='Utilisateur',
            cible_id=utilisateur.pk,
        )
        return Response(self.get_serializer(utilisateur).data)


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [EstAdministrateur]


class AttributionRoleViewSet(viewsets.ModelViewSet):
    queryset = AttributionRole.objects.select_related(
        'utilisateur',
        'role',
        'affectation_structure',
        'affectation_structure__structure',
    )
    serializer_class = AttributionRoleSerializer
    permission_classes = [EstAdministrateur]


class EtudiantViewSet(viewsets.ModelViewSet):
    queryset = Etudiant.objects.select_related('utilisateur')
    serializer_class = EtudiantSerializer
    permission_classes = [EstResponsable]


class EnseignantViewSet(viewsets.ModelViewSet):
    queryset = Enseignant.objects.select_related('utilisateur')
    serializer_class = EnseignantSerializer
    permission_classes = [EstResponsable]


class PersonnelAdministratifViewSet(viewsets.ModelViewSet):
    queryset = PersonnelAdministratif.objects.select_related('utilisateur')
    serializer_class = PersonnelAdministratifSerializer
    permission_classes = [EstResponsable]


class TechnicienViewSet(viewsets.ModelViewSet):
    queryset = Technicien.objects.select_related('utilisateur').prefetch_related(
        'categories_competences'
    )
    serializer_class = TechnicienSerializer
    permission_classes = [EstResponsable]


class JournalAuditViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = JournalAudit.objects.select_related('acteur')
    serializer_class = JournalAuditSerializer
    permission_classes = [EstAdministrateur]
