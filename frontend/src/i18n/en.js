/**
 * English dictionary — TrackPanne-UN
 * Must mirror the exact structure of fr.js.
 */

const en = {
  meta: {
    title: 'TrackPanne-UN — Track the progress of your equipment issues',
  },
  brand: {
    name: 'TrackPanne-UN',
    university: 'University of Ngaoundéré',
    slogan: 'Track the progress of your equipment issues',
    homeAria: 'TrackPanne-UN Home',
    logoAlt: 'TrackPanne-UN — Track the progress of your equipment issues',
  },
  nav: {
    ariaLabel: 'Main navigation',
    about: 'About',
    consult: 'Track',
    contact: 'Contact us',
    login: 'Sign in',
    switchToDark: 'Switch to dark mode',
    switchToLight: 'Switch to light mode',
    darkTitle: 'Dark mode',
    lightTitle: 'Light mode',
    langToggleAria: 'Switch language to French',
    langToggleTitle: 'Passer en français',
  },
  statuses: {
    label: 'Lifecycle:',
    ariaLabel: 'Tracked statuses',
    pending: 'Pending',
    inProgress: 'In progress',
    resolved: 'Resolved',
    stoppedOrRejected: 'On hold / Rejected',
  },
  hero: {
    eyebrow: 'University of Ngaoundéré • Maintenance & Infrastructure',
    titleBefore: 'Track ',
    titleHighlight: 'every equipment breakdown',
    titleAfter: ' effortlessly.',
    subtitle:
      'TrackPanne-UN is a centralized digital platform to report, track, document, and close university equipment failures with full traceability.',
    primaryCta: 'Track',
    secondaryCta: 'About',
  },
  about: {
    title: 'About',
    description:
      'TrackPanne-UN is a platform dedicated to digital reporting, management, and tracking of university equipment failures. It replaces informal procedures with a centralized workflow from initial declaration to resolution and closure.',
    features: [
      {
        icone: 'alert',
        titre: 'Centralized reporting',
        description:
          'Structured breakdown logging with a unique reference, location, equipment, category, priority level, and photo attachment.',
      },
      {
        icone: 'clock',
        titre: 'Tracking & traceability',
        description:
          'Complete retention of status history, assignments, and intervention reports from initial report to closure.',
      },
      {
        icone: 'layers',
        titre: 'Facilities & equipment inventory',
        description:
          'Hierarchical organization of structures, room cataloging, and equipment management using unique inventory codes.',
      },
      {
        icone: 'chart',
        titre: 'Notifications & indicators',
        description:
          'Automated alerts on every update, material acquisition request tracking, and concise statistical dashboards.',
      },
    ],
  },
  consult: {
    title: 'Track',
    description:
      'Check the progress of a report using its unique reference, review the status change history, and follow incident resolution.',
    inputLabel: 'Report reference',
    placeholder: 'Enter the report reference',
    submit: 'Search',
    emptyRefMessage: 'Please enter a report reference.',
    connectedLaterMessage: (ref) =>
      `Live lookup for reference “${ref}” will be connected to the Django REST API (/api/signalements/pannes/).`,
  },
  contact: {
    title: 'Contact us',
    description:
      'For any question about how the platform works or for assistance, send a message using the form below.',
    locationTitle: 'University of Ngaoundéré',
    locationText:
      'TrackPanne-UN — University equipment failure management and tracking.',
    nameLabel: 'Full name',
    namePlaceholder: 'Your name',
    emailLabel: 'Email address',
    emailPlaceholder: 'Your email address',
    subjectLabel: 'Subject',
    subjectPlaceholder: 'Subject of your message',
    messageLabel: 'Message',
    messagePlaceholder: 'Describe your request or question…',
    submit: 'Send message',
    submittedMessage:
      'Your message has been prepared. Backend submission will be connected in the next step.',
  },
  notifications: {
    loginSoon:
      'The “Sign in” screen will be connected to the Django authentication API (/api/utilisateurs/).',
    closeAria: 'Close notification',
  },
}

export default en
