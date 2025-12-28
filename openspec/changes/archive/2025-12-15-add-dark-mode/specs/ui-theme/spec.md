## ADDED Requirements

### Requirement: Theme Toggle
The system SHALL provide a toggle to switch between light and dark themes.

#### Scenario: Toggle to dark mode
- **WHEN** user clicks the theme toggle switch
- **AND** current theme is light
- **THEN** the system SHALL apply dark theme styling immediately

#### Scenario: Toggle to light mode
- **WHEN** user clicks the theme toggle switch
- **AND** current theme is dark
- **THEN** the system SHALL apply light theme styling immediately

---

### Requirement: Dark Theme Styling
The system SHALL provide a cohesive dark theme design.

#### Scenario: Dark background colors
- **WHEN** dark theme is active
- **THEN** the background SHALL use dark colors (#1a1a2e, #16213e)
- **AND** text SHALL use light colors for contrast

#### Scenario: Chart adaptation
- **WHEN** dark theme is active
- **THEN** all Plotly charts SHALL use dark-compatible color schemes

---

### Requirement: Theme Persistence
The system SHALL remember the user's theme preference.

#### Scenario: Persist theme choice
- **WHEN** user selects a theme
- **THEN** the choice SHALL be saved to session state
- **AND** applied on subsequent page loads within the session
