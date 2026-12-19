/**
 * Dictionnaire français — TrackPanne-UN
 * Toutes les chaînes visibles de l'interface doivent être définies ici et dans en.js.
 */

const fr = {
  meta: {
    title: "TrackPanne-UN — Suivez l'évolution de vos pannes",
  },
  brand: {
    name: 'TrackPanne-UN',
    university: 'Université de Ngaoundéré',
    slogan: "Suivez l'évolution de vos pannes",
    homeAria: 'Accueil TrackPanne-UN',
    logoAlt: "TrackPanne-UN — Suivez l'évolution de vos pannes",
  },
  nav: {
    ariaLabel: 'Navigation principale',
    about: 'À propos',
    consult: 'Consultez',
    contact: 'Contactez-nous',
    login: 'Se connecter',
    switchToDark: 'Passer au mode sombre',
    switchToLight: 'Passer au mode clair',
    darkTitle: 'Mode sombre',
    lightTitle: 'Mode clair',
    langToggleAria: 'Changer la langue en anglais',
    langToggleTitle: 'Switch to English',
  },
  statuses: {
    label: 'Cycle de vie :',
    ariaLabel: 'Statuts suivis',
    pending: 'En attente',
    inProgress: 'En cours',
    resolved: 'Résolue',
    stoppedOrRejected: 'En arrêt / Rejetée',
  },
  hero: {
    eyebrow: 'Université de Ngaoundéré • Maintenance & Infrastructures',
    titleBefore: 'Suivez ',
    titleHighlight: "l'évolution de vos pannes",
    titleAfter: ' en toute simplicité.',
    subtitle:
      'TrackPanne-UN est une plateforme numérique centralisée pour signaler, suivre, documenter et clôturer les pannes des équipements universitaires avec une traçabilité complète.',
    primaryCta: 'Consultez',
    secondaryCta: 'À propos',
  },
  about: {
    title: 'À propos',
    description:
      "TrackPanne-UN est une plateforme dédiée au signalement, à la gestion et au suivi numérique des pannes des équipements universitaires. Elle remplace les procédures informelles par un circuit centralisé allant de la déclaration initiale jusqu'à la résolution et la clôture.",
    features: [
      {
        icone: 'alert',
        titre: 'Signalement centralisé',
        description:
          'Enregistrement structuré des pannes avec référence unique, localisation, équipement concerné, catégorie, niveau de priorité et photo.',
      },
      {
        icone: 'clock',
        titre: 'Suivi et traçabilité',
        description:
          "Conservation complète de l'historique des statuts, des affectations et des comptes rendus d'intervention depuis la déclaration jusqu'à la clôture.",
      },
      {
        icone: 'layers',
        titre: 'Inventaire des locaux et équipements',
        description:
          "Organisation hiérarchique des structures, référencement des locaux et gestion des équipements grâce à un code d'inventaire unique.",
      },
      {
        icone: 'chart',
        titre: 'Notifications et indicateurs',
        description:
          "Alertes automatiques à chaque évolution, suivi des demandes d'acquisition de matériel et tableaux de bord statistiques synthétiques.",
      },
    ],
  },
  consult: {
    title: 'Consultez',
    description:
      "Accédez à l'état d'avancement d'un signalement à partir de sa référence unique, consultez l'historique des changements de statut et suivez la résolution des incidents.",
    inputLabel: 'Référence du signalement',
    placeholder: 'Saisir la référence du signalement',
    submit: 'Rechercher',
    emptyRefMessage: 'Veuillez saisir une référence de signalement.',
    connectedLaterMessage: (ref) =>
      `La consultation en direct de la référence « ${ref} » sera reliée à l'API REST Django (/api/signalements/pannes/).`,
  },
  contact: {
    title: 'Contactez-nous',
    description:
      "Pour toute question relative au fonctionnement de la plateforme ou à une demande d'assistance, transmettez un message via le formulaire ci-dessous.",
    locationTitle: 'Université de Ngaoundéré',
    locationText:
      'TrackPanne-UN — Gestion et suivi des pannes des équipements universitaires.',
    nameLabel: 'Nom complet',
    namePlaceholder: 'Votre nom',
    emailLabel: 'Adresse e-mail',
    emailPlaceholder: 'Votre adresse e-mail',
    subjectLabel: 'Objet',
    subjectPlaceholder: 'Objet de votre message',
    messageLabel: 'Message',
    messagePlaceholder: 'Décrivez votre besoin ou votre question…',
    submit: 'Envoyer le message',
    submittedMessage:
      "Votre message a été préparé. L'envoi vers le backend sera connecté lors de la prochaine étape.",
  },
  notifications: {
    loginSoon:
      "L'écran « Se connecter » sera relié à l'API d'authentification Django (/api/utilisateurs/).",
    closeAria: 'Fermer la notification',
  },
}

export default fr
