# ResQ Codebase Architecture & Complete Source Code Review

> **Platform Overview:** **ResQ** (Smart Food Rescue Network) is an on-demand, algorithmic food redistribution platform that connects **Food Donors** (restaurants, bakeries, caterers), **NGOs / Charities** (orphanages, shelters, food banks), and **Volunteer Couriers** via automated nearest-neighbor dispatch and AI-assisted freshness estimation.

---

## Table of Contents
1. [Executive Summary & Architecture Overview](#1-executive-summary--architecture-overview)
2. [End-to-End System Data Flow & State Machine](#2-end-to-end-system-data-flow--state-machine)
3. [Complete Project Folder Tree](#3-complete-project-folder-tree)
4. [File-by-File Technical Review & Full Source Code](#4-file-by-file-technical-review--full-source-code)
   - [4.1 Project Configuration & Tooling](#41-project-configuration--tooling)
   - [4.2 Application Core & Entry Point](#42-application-core--entry-point)
   - [4.3 Routing System](#43-routing-system)
   - [4.4 Role Layout Containers](#44-role-layout-containers)
   - [4.5 Reusable Common UI Components](#45-reusable-common-ui-components)
   - [4.6 Donor Portal (Components & Pages)](#46-donor-portal-components--pages)
   - [4.7 NGO Portal (Components & Pages)](#47-ngo-portal-components--pages)
   - [4.8 Volunteer Portal (Components & Pages)](#48-volunteer-portal-components--pages)
   - [4.9 Custom React Hooks](#49-custom-react-hooks)
   - [4.10 Services & State Simulation Engine](#410-services--state-simulation-engine)
   - [4.11 Utilities & Constants](#411-utilities--constants)
5. [Evaluation Guide for ChatGPT Code Review](#5-evaluation-guide-for-chatgpt-code-review)

---

## 1. Executive Summary & Architecture Overview

The ResQ frontend architecture is structured around **Domain-Driven Design (DDD)** and **Role-Based Portals**, built on **React 19**, **Vite 8**, **Tailwind CSS 3**, and **React Router v7**.

### Three Core Actor Roles:
1. **🌱 Donor Portal (`/donor`):**
   - Enables bakeries, grocery stores, and restaurants to post surplus food.
   - Runs simulated AI Freshness prediction to calculate urgency and shelf life.
   - Real-time tracking of donation milestones (`Posted` -> `Matched` -> `Picked Up` -> `Delivered`).

2. **🏢 NGO Portal (`/ngo`):**
   - Matches nearby surplus donations algorithmically based on urgency score, perishability, and distance.
   - Allows NGO coordinators to Review, Accept, or Reject matched donations.
   - Tracks historical received food donations and volume metrics.

3. **🚴 Volunteer Courier Portal (`/volunteer`):**
   - Allows couriers to toggle their active availability for automated dispatch.
   - Employs an automated **nearest-neighbor matching engine** that assigns the closest active volunteer to rescue surplus food.
   - Provides turn-by-turn interactive map guidance (`MapView`), stage execution (`ASSIGNED` -> `PICKED_UP` -> `DELIVERED`), and tap-to-call contacts.
   - Logs impact metrics: total meals saved, distance traveled, and completed deliveries.

---

## 2. End-to-End System Data Flow & State Machine

```mermaid
flowchart TD
    subgraph Donor["1. Food Donor (Bakery / Restaurant)"]
        D1[Fill PostFoodForm] --> D2[Simulated AI Freshness Check]
        D2 --> D3[Donation Status: POSTED]
        D3 --> D4[Real-time Cross-Portal Sync]
    end

    subgraph NGO["2. NGO / Charity (Shelter / Food Bank)"]
        D4 --> N1[New Matched Donation Appears in NGO Queue]
        N1 --> N2{Review Match}
        N2 -- Reject --> N3[Return to Matching Pool]
        N2 -- Accept --> N4[Status Updated: MATCHED]
    end

    subgraph Volunteer["3. Volunteer Courier (On-Demand Rescue)"]
        N4 --> V1[Nearest-Neighbor Algorithm Dispatches Closest Volunteer]
        V1 --> V2[PickupRequestModal Alert Triggered]
        V2 -- Accept --> V3[Status: ASSIGNED]
        V3 --> V4[Waypoint 1: Drive to Donor & Pick Up Food]
        V4 --> V5[Status: PICKED_UP]
        V5 --> V6[Waypoint 2: Deliver to NGO Reception]
        V6 --> V7[Status: DELIVERED]
    end

    subgraph Impact["4. Completed Impact Audit"]
        V7 --> I1[Update Donor History: Delivered]
        V7 --> I2[Update NGO History: Food Received]
        V7 --> I3[Increment Volunteer Deliveries & Rescued Meals]
    end
```

---

## 3. Complete Project Folder Tree

```text
food-rescue-frontend/
├── .oxlintrc.json                      # Oxlint React rules & configuration
├── index.html                          # Single-page HTML entry point
├── package.json                        # Project dependencies and npm scripts
├── postcss.config.js                   # PostCSS with Tailwind & Autoprefixer
├── README.md                           # Starter documentation
├── tailwind.config.js                  # Custom themes, color palette, fonts
├── vite.config.js                      # Vite React build plugin setup
├── public/                             # Static SVGs and public assets
│   ├── favicon.svg
│   └── icons.svg
└── src/
    ├── App.css                         # Starter CSS styles
    ├── App.jsx                         # Main Router & 404 handler
    ├── index.css                       # Tailwind directives & Inter typography
    ├── main.jsx                        # React 19 root bootstrap
    ├── assets/                         # Component images & graphics
    ├── components/
    │   ├── common/                     # Reusable UI primitives
    │   │   ├── Button.jsx              # Multi-variant button component
    │   │   ├── Card.jsx                # Surface elevation card container
    │   │   ├── Input.jsx               # Form input with label & error
    │   │   ├── Loader.jsx              # Spinning async loading indicator
    │   │   └── Sidebar.jsx             # Role-aware sidebar & portal switcher
    │   ├── donor/                      # Donor-specific UI components
    │   │   ├── DonationCard.jsx        # Donation listing item preview
    │   │   ├── DonationStatusBadge.jsx # Dynamic color-coded status badge
    │   │   ├── DonorNavbar.jsx         # Donor header with quick switch pills
    │   │   ├── FreshnessResultCard.jsx # Post-submission AI result card
    │   │   └── PostFoodForm.jsx        # Food listing metadata input form
    │   ├── ngo/                        # NGO-specific UI components
    │   │   ├── AcceptRejectButtons.jsx # Decision action buttons
    │   │   ├── MatchedDonationCard.jsx # Algorithmic match review card
    │   │   ├── NGONavbar.jsx           # NGO header with verified badge
    │   │   └── UrgencyBadge.jsx        # Urgency level pill indicator
    │   └── volunteer/                  # Courier-specific UI components
    │       ├── AssignedPickupCard.jsx  # Active mission overview card
    │       ├── AvailabilityToggle.jsx  # Courier online/offline toggle
    │       ├── DeliveryStepper.jsx     # 3-step delivery progress stepper
    │       ├── MapView.jsx             # Interactive GPS polyline map view
    │       ├── PickupRequestModal.jsx  # Automated nearest-neighbor alert
    │       ├── RouteSummaryCard.jsx    # Turn-by-turn waypoint instructions
    │       └── VolunteerNavbar.jsx     # Volunteer header with rating
    ├── hooks/                          # Custom React Hooks
    │   ├── useDonations.js             # Donor listings data hook
    │   ├── useMatchedDonations.js      # NGO algorithmic matches hook
    │   └── useVolunteerPickups.js      # Courier mission state machine hook
    ├── layouts/                        # Role-specific master layouts
    │   ├── DonorLayout.jsx             # Donor sidebar + navbar container
    │   ├── NGOLayout.jsx               # NGO sidebar + navbar container
    │   └── VolunteerLayout.jsx         # Volunteer sidebar + navbar container
    ├── pages/
    │   ├── donor/                      # Donor portal pages
    │   │   ├── DonationDetailPage.jsx  # Single donation full details
    │   │   ├── DonorDashboard.jsx      # Donor impact metrics & recent posts
    │   │   ├── MyDonationsPage.jsx     # Tab-filtered donations list
    │   │   └── PostFoodPage.jsx        # Food listing form + AI result view
    │   ├── ngo/                        # NGO portal pages
    │   │   ├── DonationHistoryPage.jsx # Past received food audit table
    │   │   ├── MatchedDonationsPage.jsx# Urgent matches queue
    │   │   └── NGODashboard.jsx        # NGO overview & top urgent alerts
    │   └── volunteer/                  # Volunteer portal pages
    │       ├── ActivePickupPage.jsx    # Live mission execution & navigation
    │       ├── DeliveryHistoryPage.jsx # Past missions log (table + cards)
    │       └── VolunteerDashboard.jsx  # Courier control hub & dispatch
    ├── routes/                         # Modular route definitions
    │   ├── DonorRoutes.jsx             # /donor/* sub-routes
    │   ├── NGORoutes.jsx               # /ngo/* sub-routes
    │   └── VolunteerRoutes.jsx         # /volunteer/* sub-routes
    ├── services/                       # API integration & state simulation
    │   ├── donorService.js             # Donor API operations & AI simulation
    │   ├── mockData.js                 # Initial seed records & mock profiles
    │   ├── ngoService.js               # NGO matching & acceptance logic
    │   └── volunteerService.js         # Nearest-neighbor courier dispatch
    └── utils/                          # Common helpers
        ├── constants.js                # System enums & donation statuses
        └── formatters.js               # Date formatters & status styling
```

---

## 4. File-by-File Technical Review & Full Source Code

## 4.1 Project Configuration & Tooling

### `package.json`

- **Layer / Category:** Project Configuration & Tooling
- **What It Does:** Project manifest defining dependencies, devDependencies, and npm lifecycle scripts (dev, build, lint, preview).
- **Why It Exists & Design Decisions:** Declares modern frontend stack: React 19, React Router v7, Axios, Tailwind CSS v3, and Vite 8 for fast HMR compilation.

```json
{
  "name": "food-rescue-frontend",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "lint": "oxlint",
    "preview": "vite preview"
  },
  "dependencies": {
    "axios": "^1.20.0",
    "react": "^19.2.8",
    "react-dom": "^19.2.8",
    "react-icons": "^5.7.0",
    "react-router-dom": "^7.18.4"
  },
  "devDependencies": {
    "@types/react": "^19.2.18",
    "@types/react-dom": "^19.2.7",
    "@vitejs/plugin-react": "^6.1.1",
    "autoprefixer": "^10.6.1",
    "oxlint": "^1.81.0",
    "postcss": "^8.5.28",
    "tailwindcss": "^3.4.19",
    "vite": "^8.3.0"
  }
}
```

---

### `vite.config.js`

- **Layer / Category:** Project Configuration & Tooling
- **What It Does:** Vite configuration file utilizing @vitejs/plugin-react.
- **Why It Exists & Design Decisions:** Configures lightning-fast local development server with Hot Module Replacement (HMR) and optimized Rollup production bundling.

```javascript
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
})
```

---

### `tailwind.config.js`

- **Layer / Category:** Project Configuration & Tooling
- **What It Does:** Tailwind CSS design system configuration defining content paths, custom color palettes (primary greens, accents), and typography.
- **Why It Exists & Design Decisions:** Standardizes theme tokens across all three portals (Donor, NGO, Volunteer) ensuring cohesive UI aesthetics and utility-first styling.

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#f0fdf4',
          100: '#dcfce7',
          500: '#22c55e',
          600: '#16a34a',
          700: '#15803d',
        },
        accent: {
          500: '#f59e0b',
          600: '#d97706',
        }
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
```

---

### `postcss.config.js`

- **Layer / Category:** Project Configuration & Tooling
- **What It Does:** PostCSS processing configuration enabling Tailwind CSS and Autoprefixer.
- **Why It Exists & Design Decisions:** Ensures cross-browser CSS compatibility and transforms modern Tailwind directives into standard CSS.

```javascript
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

---

### `.oxlintrc.json`

- **Layer / Category:** Project Configuration & Tooling
- **What It Does:** Oxlint static code analysis configuration enabling React and Oxc linting rules.
- **Why It Exists & Design Decisions:** Enforces React hooks rules and component export conventions at native Rust speed without ESLint overhead.

```json
{
  "$schema": "./node_modules/oxlint/configuration_schema.json",
  "plugins": ["react", "oxc"],
  "rules": {
    "react/rules-of-hooks": "error",
    "react/only-export-components": ["warn", { "allowConstantExport": true }]
  }
}
```

---

### `index.html`

- **Layer / Category:** Project Configuration & Tooling
- **What It Does:** Single Page Application (SPA) HTML entry point containing meta viewport, title, favicon, and root DOM mount point.
- **Why It Exists & Design Decisions:** Minimal HTML skeleton that bootstraps the Vite bundler and loads /src/main.jsx.

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>food-rescue-frontend</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
```

---

### `README.md`

- **Layer / Category:** Project Configuration & Tooling
- **What It Does:** Project documentation template generated by Vite React setup.
- **Why It Exists & Design Decisions:** Provides default getting-started instructions and plugin references.

```markdown
# React + Vite

This template provides a minimal setup to get React working in Vite with HMR and some Oxlint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the Oxlint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and Oxlint's TypeScript related rules in your project.
```

---

## 4.2 Application Core & Entry Point

### `src/main.jsx`

- **Layer / Category:** Application Core
- **What It Does:** Application JavaScript entry point that mounts the React component tree into document.getElementById("root") within React.StrictMode.
- **Why It Exists & Design Decisions:** Standard React 19 root bootstrap ensuring strict lifecycle checks and global stylesheet imports (index.css).

```jsx
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App.jsx';
import './index.css';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
```

---

### `src/App.jsx`

- **Layer / Category:** Application Core
- **What It Does:** Root routing component using BrowserRouter that sets up top-level routing, redirects "/" to "/donor", and mounts sub-routers for Donor, NGO, and Volunteer portals.
- **Why It Exists & Design Decisions:** Centralizes high-level routing, enables clean role-based sub-routing paths (/donor/*, /ngo/*, /volunteer/*), and provides a 404 fallback page.

```jsx
import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import DonorRoutes from './routes/DonorRoutes';
import NGORoutes from './routes/NGORoutes';
import VolunteerRoutes from './routes/VolunteerRoutes';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Redirect root to donor dashboard for now, as requested in the scope */}
        <Route path="/" element={<Navigate to="/donor" replace />} />
        
        {/* Donor Module Routes */}
        <Route path="/donor/*" element={<DonorRoutes />} />

        {/* NGO Module Routes */}
        <Route path="/ngo/*" element={<NGORoutes />} />

        {/* Volunteer Module Routes */}
        <Route path="/volunteer/*" element={<VolunteerRoutes />} />
        
        {/* Catch-all for 404 */}
        <Route path="*" element={
          <div className="flex h-screen items-center justify-center bg-gray-50">
            <div className="text-center">
              <h1 className="text-4xl font-bold text-gray-900 mb-2">404</h1>
              <p className="text-gray-600">Page not found</p>
            </div>
          </div>
        } />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
```

---

### `src/index.css`

- **Layer / Category:** Application Core
- **What It Does:** Global stylesheet importing the Google Inter font family, Tailwind directives (@tailwind base, components, utilities), and global body defaults.
- **Why It Exists & Design Decisions:** Establishes base typography, background color (#f9fafb / gray-50), and antialiasing across all pages.

```css
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  body {
    @apply bg-gray-50 text-gray-800 font-sans antialiased;
  }
}
```

---

### `src/App.css`

- **Layer / Category:** Application Core
- **What It Does:** Vite template demo styles and 3D hero animation classes.
- **Why It Exists & Design Decisions:** Retained from starter template; can be pruned or utilized for special animated hero sections.

```css
.counter {
  font-size: 16px;
  padding: 5px 10px;
  border-radius: 5px;
  color: var(--accent);
  background: var(--accent-bg);
  border: 2px solid transparent;
  transition: border-color 0.3s;
  margin-bottom: 24px;

  &:hover {
    border-color: var(--accent-border);
  }
  &:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
  }
}

.hero {
  position: relative;

  .base,
  .framework,
  .vite {
    inset-inline: 0;
    margin: 0 auto;
  }

  .base {
    width: 170px;
    position: relative;
    z-index: 0;
  }

  .framework,
  .vite {
    position: absolute;
  }

  .framework {
    z-index: 1;
    top: 34px;
    height: 28px;
    transform: perspective(2000px) rotateZ(300deg) rotateX(44deg) rotateY(39deg)
      scale(1.4);
  }

  .vite {
    z-index: 0;
    top: 107px;
    height: 26px;
    width: auto;
    transform: perspective(2000px) rotateZ(300deg) rotateX(40deg) rotateY(39deg)
      scale(0.8);
  }
}

#center {
  display: flex;
  flex-direction: column;
  gap: 25px;
  place-content: center;
  place-items: center;
  flex-grow: 1;

  @media (max-width: 1024px) {
    padding: 32px 20px 24px;
    gap: 18px;
  }
}

#next-steps {
  display: flex;
  border-top: 1px solid var(--border);
  text-align: left;

  & > div {
    flex: 1 1 0;
    padding: 32px;
    @media (max-width: 1024px) {
      padding: 24px 20px;
    }
  }

  .icon {
    margin-bottom: 16px;
    width: 22px;
    height: 22px;
  }

  @media (max-width: 1024px) {
    flex-direction: column;
    text-align: center;
  }
}

#docs {
  border-right: 1px solid var(--border);

  @media (max-width: 1024px) {
    border-right: none;
    border-bottom: 1px solid var(--border);
  }
}

#next-steps ul {
  list-style: none;
  padding: 0;
  display: flex;
  gap: 8px;
  margin: 32px 0 0;

  .logo {
    height: 18px;
  }

  a {
    color: var(--text-h);
    font-size: 16px;
    border-radius: 6px;
    background: var(--social-bg);
    display: flex;
    padding: 6px 12px;
    align-items: center;
    gap: 8px;
    text-decoration: none;
    transition: box-shadow 0.3s;

    &:hover {
      box-shadow: var(--shadow);
    }
    .button-icon {
      height: 18px;
      width: 18px;
    }
  }

  @media (max-width: 1024px) {
    margin-top: 20px;
    flex-wrap: wrap;
    justify-content: center;

    li {
      flex: 1 1 calc(50% - 8px);
    }

    a {
      width: 100%;
      justify-content: center;
      box-sizing: border-box;
    }
  }
}

#spacer {
  height: 88px;
  border-top: 1px solid var(--border);
  @media (max-width: 1024px) {
    height: 48px;
  }
}

.ticks {
  position: relative;
  width: 100%;

  &::before,
  &::after {
    content: '';
    position: absolute;
    top: -4.5px;
    border: 5px solid transparent;
  }

  &::before {
    left: 0;
    border-left-color: var(--border);
  }
  &::after {
    right: 0;
    border-right-color: var(--border);
  }
}
```

---

## 4.3 Routing System

### `src/routes/DonorRoutes.jsx`

- **Layer / Category:** Routing System
- **What It Does:** Route configuration for the Donor portal wrapped inside DonorLayout. Defines routes for Dashboard, Post Food, My Donations, and Donation Details (:id).
- **Why It Exists & Design Decisions:** Separates donor navigation logic from other roles, maintaining modular routing and layout inheritance.

```jsx
import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import DonorLayout from '../layouts/DonorLayout';
import DonorDashboard from '../pages/donor/DonorDashboard';
import PostFoodPage from '../pages/donor/PostFoodPage';
import MyDonationsPage from '../pages/donor/MyDonationsPage';
import DonationDetailPage from '../pages/donor/DonationDetailPage';

const DonorRoutes = () => {
  return (
    <Routes>
      <Route path="/" element={<DonorLayout />}>
        {/* Default route redirects to dashboard */}
        <Route index element={<DonorDashboard />} />
        
        <Route path="post" element={<PostFoodPage />} />
        <Route path="donations" element={<MyDonationsPage />} />
        <Route path="donations/:id" element={<DonationDetailPage />} />
        
        {/* Catch-all route within donor layout */}
        <Route path="*" element={<Navigate to="/donor" replace />} />
      </Route>
    </Routes>
  );
};

export default DonorRoutes;
```

---

### `src/routes/NGORoutes.jsx`

- **Layer / Category:** Routing System
- **What It Does:** Route configuration for the NGO portal wrapped in NGOLayout. Defines routes for Dashboard, Matched Donations, and Delivery History.
- **Why It Exists & Design Decisions:** Isolates NGO workflows (reviewing surplus listings, claiming food, auditing received donations) within a unified layout.

```jsx
import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import NGOLayout from '../layouts/NGOLayout';
import NGODashboard from '../pages/ngo/NGODashboard';
import MatchedDonationsPage from '../pages/ngo/MatchedDonationsPage';
import DonationHistoryPage from '../pages/ngo/DonationHistoryPage';

const NGORoutes = () => {
  return (
    <Routes>
      <Route path="/" element={<NGOLayout />}>
        {/* Default route redirects to dashboard */}
        <Route index element={<NGODashboard />} />
        
        <Route path="matches" element={<MatchedDonationsPage />} />
        <Route path="history" element={<DonationHistoryPage />} />
        
        {/* Catch-all route within ngo layout */}
        <Route path="*" element={<Navigate to="/ngo" replace />} />
      </Route>
    </Routes>
  );
};

export default NGORoutes;
```

---

### `src/routes/VolunteerRoutes.jsx`

- **Layer / Category:** Routing System
- **What It Does:** Route configuration for the Volunteer portal wrapped in VolunteerLayout. Defines routes for Dashboard, Active Pickup navigation, and Delivery History.
- **Why It Exists & Design Decisions:** Encapsulates courier workflows (availability toggling, active mission GPS routing, delivery completion) with independent layout state.

```jsx
import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import VolunteerLayout from '../layouts/VolunteerLayout';
import VolunteerDashboard from '../pages/volunteer/VolunteerDashboard';
import ActivePickupPage from '../pages/volunteer/ActivePickupPage';
import DeliveryHistoryPage from '../pages/volunteer/DeliveryHistoryPage';

const VolunteerRoutes = () => {
  return (
    <Routes>
      <Route path="/" element={<VolunteerLayout />}>
        {/* Default route index renders VolunteerDashboard */}
        <Route index element={<VolunteerDashboard />} />
        
        {/* Active pickup waypoint navigation and confirmation */}
        <Route path="active" element={<ActivePickupPage />} />
        
        {/* Past delivery records and logs */}
        <Route path="history" element={<DeliveryHistoryPage />} />
        
        {/* Catch-all route within volunteer layout */}
        <Route path="*" element={<Navigate to="/volunteer" replace />} />
      </Route>
    </Routes>
  );
};

export default VolunteerRoutes;
```

---

## 4.4 Role Layout Containers

### `src/layouts/DonorLayout.jsx`

- **Layer / Category:** Layout Layer
- **What It Does:** Layout shell for the Donor portal featuring responsive Sidebar (with mobile drawer toggle), DonorNavbar, and <Outlet /> container.
- **Why It Exists & Design Decisions:** Provides consistent navigation header and drawer for donor pages without duplicating frame markup.

```jsx
import React, { useState } from 'react';
import Sidebar from '../components/common/Sidebar';
import DonorNavbar from '../components/donor/DonorNavbar';
import { Outlet } from 'react-router-dom';

const DonorLayout = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      {/* Sidebar with mobile drawer support */}
      <Sidebar role="donor" isOpen={mobileMenuOpen} onClose={() => setMobileMenuOpen(false)} />
      
      {/* Main Content Area */}
      <div className="flex-1 flex flex-col overflow-hidden">
        <DonorNavbar onMenuClick={() => setMobileMenuOpen(!mobileMenuOpen)} />
        
        {/* Mobile menu overlay could go here */}
        
        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
          <div className="max-w-6xl mx-auto h-full">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
};

export default DonorLayout;
```

---

### `src/layouts/NGOLayout.jsx`

- **Layer / Category:** Layout Layer
- **What It Does:** Layout shell for the NGO portal featuring responsive Sidebar, NGONavbar, and <Outlet /> container.
- **Why It Exists & Design Decisions:** Maintains NGO-specific theme accents (blue/indigo), branding, and mobile drawer state across all NGO views.

```jsx
import React, { useState } from 'react';
import Sidebar from '../components/common/Sidebar';
import NGONavbar from '../components/ngo/NGONavbar';
import { Outlet } from 'react-router-dom';

const NGOLayout = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      {/* Sidebar with mobile drawer support */}
      <Sidebar role="ngo" isOpen={mobileMenuOpen} onClose={() => setMobileMenuOpen(false)} />
      
      {/* Main Content Area */}
      <div className="flex-1 flex flex-col overflow-hidden">
        <NGONavbar onMenuClick={() => setMobileMenuOpen(!mobileMenuOpen)} />
        
        {/* Mobile menu overlay could go here */}
        
        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
          <div className="max-w-6xl mx-auto h-full">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
};

export default NGOLayout;
```

---

### `src/layouts/VolunteerLayout.jsx`

- **Layer / Category:** Layout Layer
- **What It Does:** Layout shell for the Volunteer portal featuring responsive Sidebar, VolunteerNavbar, and <Outlet /> container.
- **Why It Exists & Design Decisions:** Optimized for mobile-friendly courier operations with green/emerald accents and full viewport responsiveness.

```jsx
import React, { useState } from 'react';
import Sidebar from '../components/common/Sidebar';
import VolunteerNavbar from '../components/volunteer/VolunteerNavbar';
import { Outlet } from 'react-router-dom';

const VolunteerLayout = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      {/* Sidebar with mobile drawer support */}
      <Sidebar role="volunteer" isOpen={mobileMenuOpen} onClose={() => setMobileMenuOpen(false)} />
      
      {/* Main Content Area */}
      <div className="flex-1 flex flex-col overflow-hidden">
        <VolunteerNavbar onMenuClick={() => setMobileMenuOpen(!mobileMenuOpen)} />
        
        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
          <div className="max-w-6xl mx-auto h-full">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
};

export default VolunteerLayout;
```

---

## 4.5 Reusable Common UI Components

### `src/components/common/Button.jsx`

- **Layer / Category:** Reusable Common Components
- **What It Does:** Reusable UI button component supporting multiple color/style variants: primary, secondary, danger, and ghost with focus rings and transition animations.
- **Why It Exists & Design Decisions:** Standardizes button interactions, accessible focus states, and styling consistency throughout the application.

```jsx
import React from 'react';

const Button = ({ children, variant = 'primary', className = '', ...props }) => {
  const baseStyle = "inline-flex justify-center items-center px-4 py-2 text-sm font-medium rounded-lg transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-offset-2";
  
  const variants = {
    primary: "bg-primary-600 text-white hover:bg-primary-700 focus:ring-primary-500 shadow-sm",
    secondary: "bg-white text-gray-700 border border-gray-300 hover:bg-gray-50 focus:ring-primary-500 shadow-sm",
    danger: "bg-red-600 text-white hover:bg-red-700 focus:ring-red-500 shadow-sm",
    ghost: "bg-transparent text-gray-700 hover:bg-gray-100 focus:ring-gray-500"
  };

  return (
    <button className={`${baseStyle} ${variants[variant]} ${className}`} {...props}>
      {children}
    </button>
  );
};

export default Button;
```

---

### `src/components/common/Card.jsx`

- **Layer / Category:** Reusable Common Components
- **What It Does:** Reusable UI container component with rounded corners, subtle border, shadow, and white background.
- **Why It Exists & Design Decisions:** Encapsulates common surface elevations and container padding to maintain visual hierarchy.

```jsx
import React from 'react';

const Card = ({ children, className = '', ...props }) => {
  return (
    <div 
      className={`bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden ${className}`}
      {...props}
    >
      {children}
    </div>
  );
};

export default Card;
```

---

### `src/components/common/Input.jsx`

- **Layer / Category:** Reusable Common Components
- **What It Does:** ForwardRef text input component with integrated label, error message rendering, and accessible state styling.
- **Why It Exists & Design Decisions:** Simplifies form input creation while ensuring accessible form controls (htmlFor, aria-invalid) and consistent error feedback.

```jsx
import React from 'react';

const Input = React.forwardRef(({ label, id, error, className = '', ...props }, ref) => {
  return (
    <div className={`flex flex-col ${className}`}>
      {label && (
        <label htmlFor={id} className="mb-1 text-sm font-medium text-gray-700">
          {label}
        </label>
      )}
      <input
        id={id}
        ref={ref}
        className={`px-3 py-2 bg-white border shadow-sm rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 ${
          error ? 'border-red-500' : 'border-gray-300'
        } disabled:bg-gray-50 disabled:text-gray-500 transition-colors duration-200`}
        {...props}
      />
      {error && <p className="mt-1 text-xs text-red-500">{error}</p>}
    </div>
  );
});

Input.displayName = 'Input';

export default Input;
```

---

### `src/components/common/Loader.jsx`

- **Layer / Category:** Reusable Common Components
- **What It Does:** Reusable spinning loader indicator component using react-icons BiLoaderAlt with customizable size and color.
- **Why It Exists & Design Decisions:** Provides immediate visual feedback during asynchronous API requests and page loading transitions.

```jsx
import React from 'react';
import { BiLoaderAlt } from 'react-icons/bi';

const Loader = ({ className = '', size = 24 }) => {
  return (
    <div className={`flex justify-center items-center ${className}`}>
      <BiLoaderAlt className="animate-spin text-primary-500" size={size} />
    </div>
  );
};

export default Loader;
```

---

### `src/components/common/Sidebar.jsx`

- **Layer / Category:** Reusable Common Components
- **What It Does:** Role-aware navigation drawer and desktop sidebar supporting Donor, NGO, and Volunteer modes with an integrated Portal Switcher footer.
- **Why It Exists & Design Decisions:** Enables quick cross-portal testing, displays role-specific navigation links, and handles mobile slide-over drawer transitions.

```jsx
import React from 'react';
import { NavLink, Link } from 'react-router-dom';
import { BiHomeAlt, BiPlusCircle, BiListUl, BiTransferAlt, BiBuildings, BiStore, BiCycling, BiNavigation, BiX } from 'react-icons/bi';

const Sidebar = ({ role = 'donor', isOpen = false, onClose = () => {} }) => {
  const donorItems = [
    { name: 'Dashboard', path: '/donor', icon: <BiHomeAlt size={20} /> },
    { name: 'Post Food', path: '/donor/post', icon: <BiPlusCircle size={20} /> },
    { name: 'My Donations', path: '/donor/donations', icon: <BiListUl size={20} /> },
  ];

  const ngoItems = [
    { name: 'Dashboard', path: '/ngo', icon: <BiHomeAlt size={20} /> },
    { name: 'Matched Donations', path: '/ngo/matches', icon: <BiListUl size={20} /> },
    { name: 'History', path: '/ngo/history', icon: <BiListUl size={20} /> },
  ];

  const volunteerItems = [
    { name: 'Dashboard', path: '/volunteer', icon: <BiHomeAlt size={20} /> },
    { name: 'Active Pickup', path: '/volunteer/active', icon: <BiNavigation size={20} /> },
    { name: 'Delivery History', path: '/volunteer/history', icon: <BiListUl size={20} /> },
  ];

  const isVolunteer = role === 'volunteer';
  const isNgo = role === 'ngo';
  const navItems = isVolunteer ? volunteerItems : isNgo ? ngoItems : donorItems;

  const sidebarContent = (
    <div className="flex flex-col h-full bg-white border-r border-gray-200">
      {/* Header */}
      <div className="p-6 border-b border-gray-100 flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-2xl font-black bg-gradient-to-r from-primary-600 via-emerald-600 to-teal-600 bg-clip-text text-transparent">
              ResQ
            </span>
            <span className={`text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full ${
              isVolunteer
                ? 'bg-emerald-100 text-emerald-800'
                : isNgo
                ? 'bg-blue-100 text-blue-700'
                : 'bg-primary-100 text-primary-700'
            }`}>
              {isVolunteer ? 'Volunteer Portal' : isNgo ? 'NGO Portal' : 'Donor Portal'}
            </span>
          </div>
          <p className="text-xs text-gray-400 mt-1">Smart Food Rescue Network</p>
        </div>
        <button
          onClick={onClose}
          className="p-1 rounded-lg text-gray-400 hover:text-gray-600 md:hidden"
          aria-label="Close menu"
        >
          <BiX size={24} />
        </button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-4 space-y-1.5 mt-5 overflow-y-auto">
        <p className="px-3 text-xs font-semibold text-gray-400 uppercase tracking-wider mb-2">
          {isVolunteer ? 'Volunteer Missions' : isNgo ? 'NGO Operations' : 'Donor Activities'}
        </p>
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            end={item.path === '/donor' || item.path === '/ngo' || item.path === '/volunteer'}
            onClick={onClose}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                isActive
                  ? isVolunteer
                    ? 'bg-emerald-50 text-emerald-700 font-semibold shadow-xs'
                    : isNgo
                    ? 'bg-blue-50 text-blue-700 font-semibold shadow-xs'
                    : 'bg-primary-50 text-primary-700 font-semibold shadow-xs'
                  : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
              }`
            }
          >
            {item.icon}
            {item.name}
          </NavLink>
        ))}
      </nav>

      {/* Portal Switcher Footer */}
      <div className="p-4 border-t border-gray-100 bg-gray-50/70">
        <div className="rounded-xl p-3 bg-white border border-gray-200/80 shadow-xs">
          <div className="flex items-center justify-between mb-2.5">
            <span className="text-[11px] font-bold text-gray-500 uppercase tracking-wider">Switch Portal</span>
            <BiTransferAlt className="text-gray-400" size={15} />
          </div>

          <div className="space-y-1.5">
            {role !== 'donor' && (
              <Link
                to="/donor"
                onClick={onClose}
                className="w-full flex items-center gap-2 py-1.5 px-2.5 bg-gray-50 hover:bg-primary-50 text-gray-700 hover:text-primary-700 rounded-lg text-xs font-medium border border-gray-200/70 transition-colors"
              >
                <BiStore size={15} className="text-primary-600" />
                <span>Donor Portal</span>
              </Link>
            )}

            {role !== 'ngo' && (
              <Link
                to="/ngo"
                onClick={onClose}
                className="w-full flex items-center gap-2 py-1.5 px-2.5 bg-gray-50 hover:bg-blue-50 text-gray-700 hover:text-blue-700 rounded-lg text-xs font-medium border border-gray-200/70 transition-colors"
              >
                <BiBuildings size={15} className="text-blue-600" />
                <span>NGO Portal</span>
              </Link>
            )}

            {role !== 'volunteer' && (
              <Link
                to="/volunteer"
                onClick={onClose}
                className="w-full flex items-center gap-2 py-1.5 px-2.5 bg-gray-50 hover:bg-emerald-50 text-gray-700 hover:text-emerald-700 rounded-lg text-xs font-medium border border-gray-200/70 transition-colors"
              >
                <BiCycling size={15} className="text-emerald-600" />
                <span>Volunteer Portal</span>
              </Link>
            )}
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <>
      {/* Desktop Sidebar */}
      <aside className="w-64 hidden md:flex flex-col h-full flex-shrink-0">
        {sidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {isOpen && (
        <div className="fixed inset-0 z-50 md:hidden">
          {/* Backdrop */}
          <div
            className="fixed inset-0 bg-gray-900/40 backdrop-blur-xs transition-opacity"
            onClick={onClose}
          />
          {/* Slide-over panel */}
          <div className="fixed inset-y-0 left-0 w-72 max-w-full bg-white shadow-xl z-10 animate-in slide-in-from-left duration-200">
            {sidebarContent}
          </div>
        </div>
      )}
    </>
  );
};

export default Sidebar;
```

---

## 4.6 Donor Portal (Components & Pages)

### `src/components/donor/DonationCard.jsx`

- **Layer / Category:** Donor Portal
- **What It Does:** Card displaying individual donation summaries including food photo, type, quantity, expiration countdown, matched NGO name, and status badge.
- **Why It Exists & Design Decisions:** Gives donors an at-a-glance summary of their listings with link to deep dive details.

```jsx
import React from 'react';
import { Link } from 'react-router-dom';
import { BiTime, BiMapPin } from 'react-icons/bi';
import Card from '../common/Card';
import DonationStatusBadge from './DonationStatusBadge';
import { formatDate } from '../../utils/formatters';

const DonationCard = ({ donation }) => {
  return (
    <Card className="hover:shadow-md transition-shadow group flex flex-col h-full">
      <div className="relative h-48 w-full bg-gray-200 overflow-hidden">
        <img 
          src={donation.imageUrl} 
          alt={donation.foodType} 
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
        />
        <div className="absolute top-3 right-3">
          <DonationStatusBadge status={donation.status} />
        </div>
      </div>
      
      <div className="p-5 flex-1 flex flex-col">
        <div className="flex justify-between items-start mb-2">
          <h3 className="font-semibold text-lg text-gray-900 line-clamp-1">{donation.foodType}</h3>
        </div>
        
        <p className="text-gray-600 mb-4 font-medium">
          {donation.quantity} {donation.unit}
        </p>
        
        <div className="space-y-2 mt-auto">
          <div className="flex items-center text-sm text-gray-500">
            <BiTime className="mr-2" size={16} />
            <span>Expires: {formatDate(donation.expiryTime)}</span>
          </div>
          {donation.matchedNgo && (
            <div className="flex items-center text-sm text-gray-500">
              <BiMapPin className="mr-2 text-primary-500" size={16} />
              <span>Matched: <span className="font-medium text-gray-800">{donation.matchedNgo}</span></span>
            </div>
          )}
        </div>
        
        <div className="mt-5 pt-4 border-t border-gray-100">
          <Link 
            to={`/donor/donations/${donation.id}`}
            className="text-primary-600 font-medium text-sm hover:text-primary-700 w-full inline-block text-center"
          >
            View Details
          </Link>
        </div>
      </div>
    </Card>
  );
};

export default DonationCard;
```

---

### `src/components/donor/DonationStatusBadge.jsx`

- **Layer / Category:** Donor Portal
- **What It Does:** Pill badge rendering donation status (Posted, Matched, Picked Up, Delivered) with dynamic Tailwind color mappings.
- **Why It Exists & Design Decisions:** Standardizes visual cues for donation lifecycle progression across cards and detail pages.

```jsx
import React from 'react';
import { getStatusColor } from '../../utils/formatters';

const DonationStatusBadge = ({ status, className = '' }) => {
  const colorClass = getStatusColor(status);
  
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${colorClass} ${className}`}>
      {status}
    </span>
  );
};

export default DonationStatusBadge;
```

---

### `src/components/donor/DonorNavbar.jsx`

- **Layer / Category:** Donor Portal
- **What It Does:** Header component for Donor portal featuring mobile menu trigger, portal quick-switch pills, notification bell, and donor profile badge.
- **Why It Exists & Design Decisions:** Provides sticky top navigation, instant role switching, and user identity confirmation.

```jsx
import React from 'react';
import { NavLink } from 'react-router-dom';
import { BiBell, BiUserCircle, BiMenu } from 'react-icons/bi';
import { MOCK_DONOR } from '../../services/mockData';

const DonorNavbar = ({ onMenuClick }) => {
  return (
    <header className="bg-white border-b border-gray-200 h-16 flex items-center justify-between px-4 sm:px-6 sticky top-0 z-10">
      <div className="flex items-center gap-3">
        <button 
          onClick={onMenuClick}
          className="p-2 -ml-2 text-gray-500 hover:bg-gray-100 rounded-lg md:hidden"
          aria-label="Open sidebar menu"
        >
          <BiMenu size={24} />
        </button>
        <h1 className="text-xl font-bold bg-gradient-to-r from-primary-600 to-emerald-600 bg-clip-text text-transparent md:hidden">
          ResQ
        </h1>

        {/* Quick Portal Switcher Pills */}
        <div className="flex items-center bg-gray-100/80 p-1 rounded-xl text-xs font-semibold overflow-x-auto">
          <NavLink
            to="/donor"
            className={({ isActive }) =>
              `px-2.5 sm:px-3 py-1.5 rounded-lg whitespace-nowrap transition-all ${
                isActive
                  ? 'bg-white text-primary-700 shadow-xs'
                  : 'text-gray-500 hover:text-gray-800'
              }`
            }
          >
            🌱 Donor
          </NavLink>
          <NavLink
            to="/ngo"
            className={({ isActive }) =>
              `px-2.5 sm:px-3 py-1.5 rounded-lg whitespace-nowrap transition-all ${
                isActive
                  ? 'bg-white text-blue-700 shadow-xs'
                  : 'text-gray-500 hover:text-gray-800'
              }`
            }
          >
            🏢 NGO
          </NavLink>
          <NavLink
            to="/volunteer"
            className={({ isActive }) =>
              `px-2.5 sm:px-3 py-1.5 rounded-lg whitespace-nowrap transition-all ${
                isActive
                  ? 'bg-white text-emerald-700 shadow-xs font-bold'
                  : 'text-gray-500 hover:text-gray-800'
              }`
            }
          >
            🚴 Volunteer
          </NavLink>
        </div>
      </div>
      
      <div className="flex items-center gap-4">
        <button className="relative p-2 text-gray-400 hover:text-gray-500 transition-colors" title="Notifications">
          <BiBell size={24} />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-accent-500 rounded-full"></span>
        </button>
        <div className="flex items-center gap-3 pl-4 border-l border-gray-200">
          <div className="hidden sm:block text-right">
            <p className="text-sm font-medium text-gray-900">{MOCK_DONOR.name}</p>
            <p className="text-xs text-primary-600 font-semibold">Verified Donor</p>
          </div>
          <BiUserCircle size={32} className="text-gray-400" />
        </div>
      </div>
    </header>
  );
};

export default DonorNavbar;
```

---

### `src/components/donor/FreshnessResultCard.jsx`

- **Layer / Category:** Donor Portal
- **What It Does:** Success card rendered after food submission displaying simulated AI Freshness score, distribution priority, and navigation actions.
- **Why It Exists & Design Decisions:** Provides immediate confirmation that food has been evaluated by AI algorithms and made available to nearby NGOs.

```jsx
import React from 'react';
import Card from '../common/Card';
import { BiCheckCircle, BiLeaf } from 'react-icons/bi';
import Button from '../common/Button';
import { useNavigate } from 'react-router-dom';

const FreshnessResultCard = ({ aiResult }) => {
  const navigate = useNavigate();
  
  return (
    <Card className="max-w-md mx-auto text-center border-primary-100 shadow-md">
      <div className="bg-primary-50 p-6 flex flex-col items-center justify-center">
        <div className="bg-white p-3 rounded-full shadow-sm mb-4">
          <BiLeaf size={32} className="text-primary-600" />
        </div>
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Donation Posted!</h2>
        <p className="text-gray-600">Your food has been analyzed and categorized successfully.</p>
      </div>
      
      <div className="p-6">
        <div className="bg-gray-50 rounded-lg p-4 mb-6 border border-gray-100 text-left">
          <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-2">AI Analysis Result</h3>
          <div className="flex items-center text-lg font-medium text-primary-700">
            <BiCheckCircle className="mr-2" size={24} />
            {aiResult}
          </div>
          <p className="text-sm text-gray-500 mt-2">
            This food will be prioritized for immediate distribution to nearby NGOs.
          </p>
        </div>
        
        <div className="flex flex-col gap-3">
          <Button onClick={() => navigate('/donor/donations')}>
            View My Donations
          </Button>
          <Button variant="ghost" onClick={() => window.location.reload()}>
            Post Another Item
          </Button>
        </div>
      </div>
    </Card>
  );
};

export default FreshnessResultCard;
```

---

### `src/components/donor/PostFoodForm.jsx`

- **Layer / Category:** Donor Portal
- **What It Does:** Comprehensive food listing form capturing food type, quantity, unit, photo upload, pickup address, expiry date/time, and special handling instructions.
- **Why It Exists & Design Decisions:** Collects structured food rescue metadata required for the matching algorithm and volunteer courier dispatch.

```jsx
import React, { useState } from 'react';
import Input from '../common/Input';
import Button from '../common/Button';
import Card from '../common/Card';
import { BiImageAdd } from 'react-icons/bi';

const PostFoodForm = ({ onSubmit, isLoading }) => {
  const [formData, setFormData] = useState({
    foodType: '',
    quantity: '',
    unit: 'kg',
    pickupLocation: '',
    expiryTime: '',
    notes: '',
    image: null,
  });

  const handleChange = (e) => {
    const { id, value } = e.target;
    setFormData(prev => ({ ...prev, [id]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  return (
    <Card className="max-w-2xl mx-auto p-6 md:p-8">
      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Input 
            id="foodType" 
            label="Food Type" 
            placeholder="e.g. Fresh Bread, Cooked Rice" 
            required 
            value={formData.foodType}
            onChange={handleChange}
          />
          
          <div className="flex gap-4">
            <div className="flex-1">
              <Input 
                id="quantity" 
                label="Quantity" 
                type="number" 
                min="1" 
                required 
                value={formData.quantity}
                onChange={handleChange}
              />
            </div>
            <div className="w-28 flex flex-col">
              <label htmlFor="unit" className="mb-1 text-sm font-medium text-gray-700">Unit</label>
              <select 
                id="unit" 
                className="px-3 py-2 bg-white border border-gray-300 shadow-sm rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
                value={formData.unit}
                onChange={handleChange}
              >
                <option value="kg">kg</option>
                <option value="plates">plates</option>
                <option value="liters">liters</option>
              </select>
            </div>
          </div>
        </div>

        <div>
          <label className="block mb-2 text-sm font-medium text-gray-700">Food Photo</label>
          <label htmlFor="foodPhoto" className="border-2 border-dashed border-gray-300 rounded-xl p-8 flex flex-col items-center justify-center text-gray-500 hover:bg-gray-50 transition-colors cursor-pointer bg-gray-50/50">
            <BiImageAdd size={40} className="mb-2 text-primary-400" />
            <p className="text-sm font-medium text-center">
              {formData.image ? `Selected: ${formData.image.name}` : 'Click to upload or drag and drop'}
            </p>
            {!formData.image && <p className="text-xs mt-1 text-gray-400">PNG, JPG, GIF up to 5MB</p>}
            <input 
              type="file" 
              id="foodPhoto" 
              accept="image/*" 
              className="hidden" 
              onChange={(e) => {
                if (e.target.files && e.target.files[0]) {
                  setFormData(prev => ({ ...prev, image: e.target.files[0] }));
                }
              }} 
            />
          </label>
        </div>

        <Input 
          id="pickupLocation" 
          label="Pickup Location" 
          placeholder="Enter address for pickup (Google Maps integration later)" 
          required 
          value={formData.pickupLocation}
          onChange={handleChange}
        />

        <Input 
          id="expiryTime" 
          label="Estimated Expiry Time" 
          type="datetime-local" 
          required 
          value={formData.expiryTime}
          onChange={handleChange}
        />

        <div>
          <label htmlFor="notes" className="block mb-1 text-sm font-medium text-gray-700">
            Additional Notes (Optional)
          </label>
          <textarea
            id="notes"
            rows="3"
            className="w-full px-3 py-2 bg-white border border-gray-300 shadow-sm rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 resize-none"
            placeholder="Any special handling instructions..."
            value={formData.notes}
            onChange={handleChange}
          ></textarea>
        </div>

        <div className="pt-4 border-t border-gray-100 flex justify-end">
          <Button type="submit" disabled={isLoading} className="w-full md:w-auto px-8">
            {isLoading ? 'Processing...' : 'Submit Donation'}
          </Button>
        </div>
      </form>
    </Card>
  );
};

export default PostFoodForm;
```

---

### `src/pages/donor/DonorDashboard.jsx`

- **Layer / Category:** Donor Portal
- **What It Does:** Donor dashboard displaying key metrics (Total Donations, Pending Matches, Successfully Delivered), quick "Post New Food" action, and recent donation cards.
- **Why It Exists & Design Decisions:** Acts as the primary donor landing page to track community rescue impact and initiate new listings.

```jsx
import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { BiPlus, BiPackage, BiCheckShield, BiSend } from 'react-icons/bi';
import { donorService } from '../../services/donorService';
import Loader from '../../components/common/Loader';
import DonationCard from '../../components/donor/DonationCard';

const DonorDashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadDashboard = async () => {
      try {
        const stats = await donorService.getDashboardStats();
        setData(stats);
      } catch (error) {
        console.error("Failed to fetch stats", error);
      } finally {
        setLoading(false);
      }
    };
    loadDashboard();
  }, []);

  if (loading) return <div className="h-full flex items-center justify-center"><Loader size={48} /></div>;
  if (!data) return <div>Failed to load dashboard.</div>;

  const statCards = [
    { title: 'Total Donations', value: data.stats.total, icon: <BiPackage size={24} />, color: 'text-blue-600', bg: 'bg-blue-100' },
    { title: 'Pending Match', value: data.stats.pending, icon: <BiCheckShield size={24} />, color: 'text-amber-600', bg: 'bg-amber-100' },
    { title: 'Successfully Delivered', value: data.stats.delivered, icon: <BiSend size={24} />, color: 'text-primary-600', bg: 'bg-primary-100' },
  ];

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Welcome back, {data.donorName}! 👋</h1>
          <p className="text-gray-500 mt-1">Here is the overview of your food rescue impact.</p>
        </div>
        <Link 
          to="/donor/post" 
          className="inline-flex items-center justify-center px-5 py-2.5 bg-primary-600 text-white rounded-lg font-medium hover:bg-primary-700 transition-colors shadow-sm focus:ring-2 focus:ring-primary-500 focus:ring-offset-2"
        >
          <BiPlus size={20} className="mr-2" />
          Post New Food
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {statCards.map((stat, idx) => (
          <div key={idx} className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 flex items-center gap-4 hover:shadow-md transition-shadow">
            <div className={`p-4 rounded-full ${stat.bg} ${stat.color}`}>
              {stat.icon}
            </div>
            <div>
              <p className="text-sm font-medium text-gray-500">{stat.title}</p>
              <h3 className="text-2xl font-bold text-gray-900 mt-1">{stat.value}</h3>
            </div>
          </div>
        ))}
      </div>

      <div>
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-xl font-bold text-gray-900">Recent Donations</h2>
          <Link to="/donor/donations" className="text-sm font-medium text-primary-600 hover:text-primary-700">
            View All →
          </Link>
        </div>
        
        {data.recentDonations.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {data.recentDonations.map(donation => (
              <DonationCard key={donation.id} donation={donation} />
            ))}
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-gray-100 p-12 text-center">
            <BiPackage size={48} className="mx-auto text-gray-300 mb-4" />
            <h3 className="text-lg font-medium text-gray-900">No donations yet</h3>
            <p className="text-gray-500 mt-1">Start making an impact by posting your first food donation.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default DonorDashboard;
```

---

### `src/pages/donor/PostFoodPage.jsx`

- **Layer / Category:** Donor Portal
- **What It Does:** Page hosting PostFoodForm and transitioning to FreshnessResultCard upon successful AI analysis and listing creation.
- **Why It Exists & Design Decisions:** Manages donation creation lifecycle, submission loading state, and post-submission results.

```jsx
import React, { useState } from 'react';
import PostFoodForm from '../../components/donor/PostFoodForm';
import FreshnessResultCard from '../../components/donor/FreshnessResultCard';
import { donorService } from '../../services/donorService';

const PostFoodPage = () => {
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [result, setResult] = useState(null);

  const handleSubmit = async (formData) => {
    setIsSubmitting(true);
    try {
      const response = await donorService.postDonation(formData);
      if (response.success) {
        setResult(response.aiResult);
      }
    } catch (error) {
      console.error('Error posting donation:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto py-4 animate-in fade-in duration-300">
      {!result ? (
        <>
          <div className="mb-8">
            <h1 className="text-2xl font-bold text-gray-900">Post Food Donation</h1>
            <p className="text-gray-500 mt-1">Fill in the details below. Our AI will analyze freshness and match you with the right NGO.</p>
          </div>
          <PostFoodForm onSubmit={handleSubmit} isLoading={isSubmitting} />
        </>
      ) : (
        <div className="pt-8">
          <FreshnessResultCard aiResult={result} />
        </div>
      )}
    </div>
  );
};

export default PostFoodPage;
```

---

### `src/pages/donor/MyDonationsPage.jsx`

- **Layer / Category:** Donor Portal
- **What It Does:** Filterable donation catalog supporting status tabs (All, Posted, Matched, Delivered) with responsive grid rendering.
- **Why It Exists & Design Decisions:** Allows donors to review historical donations, monitor active matches, and audit delivery completion.

```jsx
import React, { useState, useMemo } from 'react';
import { useDonations } from '../../hooks/useDonations';
import Loader from '../../components/common/Loader';
import DonationCard from '../../components/donor/DonationCard';
import { DONATION_STATUS } from '../../utils/constants';

const MyDonationsPage = () => {
  const { donations, loading } = useDonations();
  const [activeTab, setActiveTab] = useState('All');

  const tabs = ['All', DONATION_STATUS.POSTED, DONATION_STATUS.MATCHED, DONATION_STATUS.DELIVERED];

  const filteredDonations = useMemo(() => {
    if (activeTab === 'All') return donations;
    return donations.filter(d => d.status === activeTab);
  }, [donations, activeTab]);

  if (loading) return <div className="h-full flex items-center justify-center"><Loader size={48} /></div>;

  return (
    <div className="space-y-6 animate-in fade-in duration-300 h-full flex flex-col">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">My Donations</h1>
        <p className="text-gray-500 mt-1">Track and manage all your past and active food donations.</p>
      </div>

      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-6 overflow-x-auto">
          {tabs.map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`whitespace-nowrap pb-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                activeTab === tab
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              {tab}
            </button>
          ))}
        </nav>
      </div>

      <div className="flex-1 overflow-y-auto">
        {filteredDonations.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6 pb-12">
            {filteredDonations.map(donation => (
              <DonationCard key={donation.id} donation={donation} />
            ))}
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-gray-100 p-12 text-center mt-6">
            <h3 className="text-lg font-medium text-gray-900">No donations found</h3>
            <p className="text-gray-500 mt-1">You don't have any donations matching the selected filter.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default MyDonationsPage;
```

---

### `src/pages/donor/DonationDetailPage.jsx`

- **Layer / Category:** Donor Portal
- **What It Does:** Detail view displaying high-resolution food image, quantity, timestamps, AI freshness score, and matched NGO details.
- **Why It Exists & Design Decisions:** Provides full transparent visibility into individual donation records.

```jsx
import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { BiArrowBack } from 'react-icons/bi';
import { donorService } from '../../services/donorService';
import Loader from '../../components/common/Loader';
import Card from '../../components/common/Card';
import DonationStatusBadge from '../../components/donor/DonationStatusBadge';
import { formatDate } from '../../utils/formatters';

const DonationDetailPage = () => {
  const { id } = useParams();
  const [donation, setDonation] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDetails = async () => {
      try {
        const data = await donorService.getAllDonations();
        const found = data.find(d => d.id === id);
        setDonation(found);
      } finally {
        setLoading(false);
      }
    };
    fetchDetails();
  }, [id]);

  if (loading) return <div className="h-full flex items-center justify-center"><Loader size={48} /></div>;

  if (!donation) {
    return (
      <div className="text-center py-12">
        <h2 className="text-xl font-bold text-gray-800">Donation not found</h2>
        <Link to="/donor/donations" className="text-primary-600 mt-4 inline-block hover:underline">
          Back to My Donations
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6 animate-in fade-in duration-300">
      <Link to="/donor/donations" className="inline-flex items-center text-sm font-medium text-gray-500 hover:text-gray-800 transition-colors">
        <BiArrowBack className="mr-2" size={16} />
        Back to My Donations
      </Link>
      
      <Card className="overflow-hidden">
        <div className="md:flex">
          <div className="md:w-2/5 h-64 md:h-auto bg-gray-200">
            <img 
              src={donation.imageUrl} 
              alt={donation.foodType} 
              className="w-full h-full object-cover"
            />
          </div>
          <div className="p-6 md:p-8 md:w-3/5 flex flex-col justify-center">
            <div className="flex justify-between items-start mb-4">
              <h1 className="text-2xl font-bold text-gray-900">{donation.foodType}</h1>
              <DonationStatusBadge status={donation.status} className="text-sm px-3 py-1" />
            </div>
            
            <div className="grid grid-cols-2 gap-y-4 gap-x-8 mb-6">
              <div>
                <p className="text-sm text-gray-500 mb-1">Quantity</p>
                <p className="font-medium text-gray-900">{donation.quantity} {donation.unit}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500 mb-1">Posted At</p>
                <p className="font-medium text-gray-900">{formatDate(donation.postedAt)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500 mb-1">Expires At</p>
                <p className="font-medium text-gray-900">{formatDate(donation.expiryTime)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500 mb-1">AI Freshness</p>
                <p className="font-medium text-primary-600">{donation.aiFreshness || 'Pending'}</p>
              </div>
            </div>
            
            {donation.matchedNgo && (
              <div className="mt-4 p-4 bg-gray-50 rounded-lg border border-gray-100">
                <p className="text-sm text-gray-500 mb-1">Matched NGO</p>
                <p className="font-medium text-gray-900">{donation.matchedNgo}</p>
              </div>
            )}
          </div>
        </div>
      </Card>
    </div>
  );
};

export default DonationDetailPage;
```

---

## 4.7 NGO Portal (Components & Pages)

### `src/components/ngo/AcceptRejectButtons.jsx`

- **Layer / Category:** NGO Portal
- **What It Does:** Action button pair allowing NGOs to Accept or Reject an algorithmic donation match with disabled loading state.
- **Why It Exists & Design Decisions:** Provides clear, binary decision controls for NGOs to claim surplus food or decline to pass it to the next organization.

```jsx
import React from 'react';
import Button from '../common/Button';

const AcceptRejectButtons = ({ onAccept, onReject, isProcessing }) => {
  return (
    <div className="flex gap-3 mt-4">
      <Button 
        type="button"
        className="flex-1 bg-white text-red-600 border border-red-200 hover:bg-red-50"
        onClick={onReject}
        disabled={isProcessing}
      >
        Reject Match
      </Button>
      <Button 
        type="button"
        className="flex-1 bg-green-600 hover:bg-green-700 text-white"
        onClick={onAccept}
        disabled={isProcessing}
      >
        Accept Donation
      </Button>
    </div>
  );
};

export default AcceptRejectButtons;
```

---

### `src/components/ngo/MatchedDonationCard.jsx`

- **Layer / Category:** NGO Portal
- **What It Does:** Interactive card showing an AI-matched donation with image, urgency badge, distance, expiry, and accept/reject action handling.
- **Why It Exists & Design Decisions:** Enables NGO coordinators to quickly evaluate proximity, urgency, and quantity before claiming a donation.

```jsx
import React, { useState } from 'react';
import Card from '../common/Card';
import UrgencyBadge from './UrgencyBadge';
import AcceptRejectButtons from './AcceptRejectButtons';
import { BiTime, BiMap, BiCheckCircle } from 'react-icons/bi';
import { ngoService } from '../../services/ngoService';

const MatchedDonationCard = ({ donation, onActionComplete }) => {
  const [status, setStatus] = useState('idle'); // idle, processing, accepted, rejected

  const handleAccept = async () => {
    setStatus('processing');
    try {
      await ngoService.acceptMatch(donation.id);
      setStatus('accepted');
      if (onActionComplete) setTimeout(onActionComplete, 1600);
    } catch {
      setStatus('idle');
    }
  };

  const handleReject = async () => {
    setStatus('processing');
    try {
      await ngoService.rejectMatch(donation.id);
      setStatus('rejected');
      if (onActionComplete) setTimeout(onActionComplete, 1600);
    } catch {
      setStatus('idle');
    }
  };

  if (status === 'accepted') {
    return (
      <Card className="p-6 bg-green-50 border-green-200 flex flex-col items-center justify-center text-center animate-in fade-in zoom-in duration-300 min-h-[300px]">
        <BiCheckCircle className="text-green-500 text-5xl mb-3" />
        <h3 className="text-xl font-bold text-green-900 mb-2">Match Accepted!</h3>
        <p className="text-green-700 text-sm">Volunteer will be assigned shortly to pick up the donation from {donation.donorName}.</p>
      </Card>
    );
  }

  if (status === 'rejected') {
    return (
      <Card className="p-6 bg-amber-50 border-amber-200 flex flex-col items-center justify-center text-center animate-in fade-in zoom-in duration-300 min-h-[300px]">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-amber-500 mb-4"></div>
        <h3 className="text-xl font-bold text-amber-900 mb-2">Match Rejected</h3>
        <p className="text-amber-700 text-sm">Finding the next best NGO match...</p>
      </Card>
    );
  }

  return (
    <Card className="overflow-hidden flex flex-col h-full animate-in fade-in duration-300">
      <div className="relative h-48 w-full">
        <img src={donation.imageUrl} alt={donation.foodType} className="w-full h-full object-cover" />
        <div className="absolute top-3 right-3">
          <UrgencyBadge urgency={donation.urgency} />
        </div>
      </div>
      
      <div className="p-5 flex-1 flex flex-col">
        <div className="flex justify-between items-start mb-2">
          <h3 className="text-lg font-bold text-gray-900 line-clamp-1">{donation.foodType}</h3>
          <span className="bg-primary-100 text-primary-800 text-xs font-semibold px-2 py-1 rounded">
            {donation.aiFreshness} Freshness
          </span>
        </div>
        
        <p className="text-gray-600 text-sm mb-4 font-medium">From: {donation.donorName}</p>
        
        <div className="space-y-2 mb-4 flex-1">
          <div className="flex items-center text-sm text-gray-600">
            <span className="font-medium text-gray-700 w-20">Quantity:</span>
            <span>{donation.quantity} {donation.unit}</span>
          </div>
          <div className="flex items-center text-sm text-gray-600">
            <BiMap className="mr-2 text-gray-400" size={16} />
            <span>{donation.distance} away</span>
          </div>
          <div className="flex items-center text-sm text-gray-600">
            <BiTime className="mr-2 text-gray-400" size={16} />
            <span>Expires: {new Date(donation.expiryTime).toLocaleString(undefined, {
              month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit'
            })}</span>
          </div>
        </div>
        
        <AcceptRejectButtons 
          onAccept={handleAccept} 
          onReject={handleReject} 
          isProcessing={status === 'processing'}
        />
      </div>
    </Card>
  );
};

export default MatchedDonationCard;
```

---

### `src/components/ngo/NGONavbar.jsx`

- **Layer / Category:** NGO Portal
- **What It Does:** Header component for NGO portal featuring portal switcher pills, notification badge, and verified NGO organization identity.
- **Why It Exists & Design Decisions:** Ensures seamless portal navigation and displays NGO accreditation context.

```jsx
import React from 'react';
import { NavLink } from 'react-router-dom';
import { BiMenu, BiBell, BiBuildingHouse } from 'react-icons/bi';
import { MOCK_NGO } from '../../services/ngoService';

const NGONavbar = ({ onMenuClick }) => {
  return (
    <header className="bg-white border-b border-gray-200 h-16 flex items-center justify-between px-4 sm:px-6 sticky top-0 z-10">
      <div className="flex items-center gap-3">
        <button 
          onClick={onMenuClick}
          className="text-gray-500 hover:text-gray-700 focus:outline-none p-2 -ml-2 md:hidden"
          aria-label="Open sidebar menu"
        >
          <BiMenu size={24} />
        </button>
        <h1 className="text-xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent md:hidden">
          ResQ
        </h1>

        {/* Quick Portal Switcher Pills */}
        <div className="flex items-center bg-gray-100/80 p-1 rounded-xl text-xs font-semibold overflow-x-auto">
          <NavLink
            to="/donor"
            className={({ isActive }) =>
              `px-2.5 sm:px-3 py-1.5 rounded-lg whitespace-nowrap transition-all ${
                isActive
                  ? 'bg-white text-primary-700 shadow-xs'
                  : 'text-gray-500 hover:text-gray-800'
              }`
            }
          >
            🌱 Donor
          </NavLink>
          <NavLink
            to="/ngo"
            className={({ isActive }) =>
              `px-2.5 sm:px-3 py-1.5 rounded-lg whitespace-nowrap transition-all ${
                isActive
                  ? 'bg-white text-blue-700 shadow-xs'
                  : 'text-gray-500 hover:text-gray-800'
              }`
            }
          >
            🏢 NGO
          </NavLink>
          <NavLink
            to="/volunteer"
            className={({ isActive }) =>
              `px-2.5 sm:px-3 py-1.5 rounded-lg whitespace-nowrap transition-all ${
                isActive
                  ? 'bg-white text-emerald-700 shadow-xs font-bold'
                  : 'text-gray-500 hover:text-gray-800'
              }`
            }
          >
            🚴 Volunteer
          </NavLink>
        </div>
      </div>

      <div className="flex items-center gap-4">
        <button className="relative p-2 text-gray-400 hover:text-gray-600 transition-colors" title="Notifications">
          <BiBell size={24} />
          <span className="absolute top-1.5 right-1.5 block h-2 w-2 rounded-full bg-red-500 ring-2 ring-white"></span>
        </button>
        <div className="flex items-center gap-3 pl-4 border-l border-gray-200">
          <div className="hidden sm:block text-right">
            <p className="text-sm font-medium text-gray-900">{MOCK_NGO.name}</p>
            <p className="text-xs text-blue-600 font-semibold">Verified NGO</p>
          </div>
          <div className="h-9 w-9 rounded-full bg-blue-100 flex items-center justify-center text-blue-700 font-bold text-sm shadow-xs">
            <BiBuildingHouse size={18} />
          </div>
        </div>
      </div>
    </header>
  );
};

export default NGONavbar;
```

---

### `src/components/ngo/UrgencyBadge.jsx`

- **Layer / Category:** NGO Portal
- **What It Does:** Color-coded badge indicating match urgency level (High: Red, Medium: Amber, Low: Green).
- **Why It Exists & Design Decisions:** Visualizes urgency score based on food perishability so volunteers and NGOs can prioritize rapid interventions.

```jsx
import React from 'react';

const UrgencyBadge = ({ urgency }) => {
  const getStyles = () => {
    switch (urgency?.toLowerCase()) {
      case 'high':
        return 'bg-red-100 text-red-800 border-red-200';
      case 'medium':
        return 'bg-amber-100 text-amber-800 border-amber-200';
      case 'low':
        return 'bg-green-100 text-green-800 border-green-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  return (
    <span className={`px-2.5 py-0.5 rounded-full text-xs font-medium border ${getStyles()}`}>
      {urgency} Urgency
    </span>
  );
};

export default UrgencyBadge;
```

---

### `src/pages/ngo/NGODashboard.jsx`

- **Layer / Category:** NGO Portal
- **What It Does:** NGO overview page featuring metric cards (Pending Matches, Accepted Today, Total Received kg) and high-urgency rescue alerts.
- **Why It Exists & Design Decisions:** Enables NGO staff to spot urgent expiring food donations immediately upon login.

```jsx
import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import Card from '../../components/common/Card';
import UrgencyBadge from '../../components/ngo/UrgencyBadge';
import { useMatchedDonations } from '../../hooks/useMatchedDonations';
import { ngoService } from '../../services/ngoService';
import { BiChevronRight, BiTime, BiCheckShield, BiTrendingUp } from 'react-icons/bi';

const NGODashboard = () => {
  const [profile, setProfile] = useState(null);
  const { donations, isLoading } = useMatchedDonations();

  useEffect(() => {
    const fetchProfile = async () => {
      const data = await ngoService.getNgoProfile();
      setProfile(data);
    };
    fetchProfile();
  }, []);

  if (isLoading || !profile) {
    return <div className="flex justify-center py-20"><div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-500"></div></div>;
  }

  // Get top 3 urgent donations for quick view
  const recentMatches = donations.slice(0, 3);

  return (
    <div className="space-y-6 animate-in fade-in duration-300 pb-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Welcome, {profile.name}!</h1>
        <p className="text-gray-500 mt-1">Here's your food rescue overview for today.</p>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card className="p-6 bg-amber-50 border-amber-100">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-amber-100 rounded-lg text-amber-600">
              <BiTime size={24} />
            </div>
            <div>
              <p className="text-sm font-medium text-amber-800">Pending Matches</p>
              <h3 className="text-2xl font-bold text-amber-900">{donations.length}</h3>
            </div>
          </div>
        </Card>
        
        <Card className="p-6 bg-green-50 border-green-100">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-green-100 rounded-lg text-green-600">
              <BiCheckShield size={24} />
            </div>
            <div>
              <p className="text-sm font-medium text-green-800">Accepted Today</p>
              <h3 className="text-2xl font-bold text-green-900">12</h3>
            </div>
          </div>
        </Card>

        <Card className="p-6 bg-blue-50 border-blue-100">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-blue-100 rounded-lg text-blue-600">
              <BiTrendingUp size={24} />
            </div>
            <div>
              <p className="text-sm font-medium text-blue-800">Total Received (Month)</p>
              <h3 className="text-2xl font-bold text-blue-900">345 kg</h3>
            </div>
          </div>
        </Card>
      </div>

      {/* Recent Matched Donations */}
      <div className="mt-8">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-gray-900">Urgent Matches</h2>
          <Link to="/ngo/matches" className="text-primary-600 hover:text-primary-700 font-medium text-sm flex items-center">
            View All Matches <BiChevronRight size={20} />
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {recentMatches.map(donation => (
            <Card key={donation.id} className="p-5 flex flex-col h-full border-l-4 border-l-red-500">
              <div className="flex justify-between items-start mb-3">
                <h3 className="font-semibold text-gray-900 line-clamp-1">{donation.foodType}</h3>
                <UrgencyBadge urgency={donation.urgency} />
              </div>
              <div className="text-sm text-gray-600 space-y-1 mb-4 flex-1">
                <p>From: <span className="font-medium text-gray-800">{donation.donorName}</span></p>
                <p>Distance: {donation.distance}</p>
                <p className="text-red-600 font-medium text-xs mt-2">
                  Expires: {new Date(donation.expiryTime).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
                </p>
              </div>
              <Link to="/ngo/matches" className="text-center w-full bg-primary-50 text-primary-700 py-2 rounded font-medium hover:bg-primary-100 transition-colors text-sm">
                Review Match
              </Link>
            </Card>
          ))}
          
          {recentMatches.length === 0 && (
            <div className="col-span-3 text-center py-10 text-gray-500 bg-white rounded-xl border border-gray-200">
              No pending matches right now. Check back later!
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default NGODashboard;
```

---

### `src/pages/ngo/MatchedDonationsPage.jsx`

- **Layer / Category:** NGO Portal
- **What It Does:** Main NGO match review page displaying all nearby AI-recommended surplus food items sorted by urgency score with accept/reject handlers.
- **Why It Exists & Design Decisions:** Core operational screen where NGOs claim meals for distribution to shelters and orphanages.

```jsx
import React from 'react';
import MatchedDonationCard from '../../components/ngo/MatchedDonationCard';
import { useMatchedDonations } from '../../hooks/useMatchedDonations';

const MatchedDonationsPage = () => {
  const { donations, isLoading, refetch } = useMatchedDonations();

  if (isLoading) {
    return <div className="flex justify-center py-20"><div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-500"></div></div>;
  }

  return (
    <div className="animate-in fade-in duration-300 pb-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Matched Donations</h1>
        <p className="text-gray-500 mt-1">Review and accept AI-matched food donations in your area. Sorted by urgency.</p>
      </div>

      {donations.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {donations.map(donation => (
            <MatchedDonationCard 
              key={donation.id} 
              donation={donation} 
              onActionComplete={refetch}
            />
          ))}
        </div>
      ) : (
        <div className="text-center py-16 bg-white rounded-xl border border-gray-200 shadow-sm">
          <h3 className="text-lg font-medium text-gray-900 mb-2">No pending matches</h3>
          <p className="text-gray-500">You're all caught up! We'll notify you when there are new matches.</p>
        </div>
      )}
    </div>
  );
};

export default MatchedDonationsPage;
```

---

### `src/pages/ngo/DonationHistoryPage.jsx`

- **Layer / Category:** NGO Portal
- **What It Does:** Audit log table for NGOs listing past donations received, donor names, food quantities, delivery dates, and status filters.
- **Why It Exists & Design Decisions:** Provides compliance, record keeping, and supply-chain auditing for food received.

```jsx
import React, { useState, useEffect } from 'react';
import Card from '../../components/common/Card';
import { ngoService } from '../../services/ngoService';
import { BiFilterAlt } from 'react-icons/bi';

const DonationHistoryPage = () => {
  const [history, setHistory] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [filter, setFilter] = useState('All');

  useEffect(() => {
    const fetchHistory = async () => {
      setIsLoading(true);
      const data = await ngoService.getDonationHistory();
      setHistory(data);
      setIsLoading(false);
    };
    fetchHistory();
  }, []);

  const filteredHistory = filter === 'All' 
    ? history 
    : history.filter(item => item.status === filter);

  if (isLoading) {
    return <div className="flex justify-center py-20"><div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-500"></div></div>;
  }

  return (
    <div className="animate-in fade-in duration-300 pb-8">
      <div className="mb-8 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Donation History</h1>
          <p className="text-gray-500 mt-1">View all past donations your NGO has received.</p>
        </div>
        
        <div className="flex items-center gap-2 bg-white border border-gray-300 rounded-lg px-3 py-2 shadow-sm">
          <BiFilterAlt className="text-gray-400" />
          <select 
            className="bg-transparent text-sm font-medium text-gray-700 focus:outline-none cursor-pointer"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option value="All">All Statuses</option>
            <option value="Delivered">Delivered</option>
            <option value="Cancelled">Cancelled</option>
          </select>
        </div>
      </div>

      <Card className="overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Date</th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Donor</th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Food Type</th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Quantity</th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {filteredHistory.length > 0 ? (
                filteredHistory.map((item) => (
                  <tr key={item.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">{new Date(item.date).toLocaleDateString()}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{item.donorName}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">{item.foodType}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">{item.quantity} {item.unit}</td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2.5 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${
                        item.status === 'Delivered' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                      }`}>
                        {item.status}
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="5" className="px-6 py-8 text-center text-gray-500 text-sm">
                    No donations found matching this filter.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
};

export default DonationHistoryPage;
```

---

## 4.8 Volunteer Portal (Components & Pages)

### `src/components/volunteer/AssignedPickupCard.jsx`

- **Layer / Category:** Volunteer Portal
- **What It Does:** Dashboard mission card detailing active pickup ID, food items, pickup/dropoff waypoints, total route distance, ETA, and direct action CTA.
- **Why It Exists & Design Decisions:** Serves as the courier launchpad on the volunteer dashboard to review current mission details and jump into turn-by-turn navigation.

```jsx
import React from 'react';
import { Link } from 'react-router-dom';
import { BiNavigation, BiStore, BiBuildingHouse, BiTimeFive, BiRightArrowAlt } from 'react-icons/bi';
import Card from '../common/Card';
import UrgencyBadge from '../ngo/UrgencyBadge';

const AssignedPickupCard = ({ pickup }) => {
  if (!pickup) return null;

  const isPickedUp = pickup.stage === 'PICKED_UP';
  const isDelivered = pickup.stage === 'DELIVERED';

  return (
    <Card className="border-l-4 border-l-emerald-500 shadow-sm hover:shadow-md transition-shadow">
      <div className="p-5 sm:p-6">
        {/* Top Header Row */}
        <div className="flex flex-wrap items-center justify-between gap-2 pb-4 border-b border-gray-100">
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono font-bold bg-gray-100 text-gray-700 px-2.5 py-1 rounded-md">
              {pickup.id}
            </span>
            <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-emerald-100 text-emerald-800">
              {isDelivered ? 'Delivered' : isPickedUp ? 'En Route to NGO' : 'Assigned (Pickup Pending)'}
            </span>
          </div>
          <UrgencyBadge urgency={pickup.urgency} />
        </div>

        {/* Food details */}
        <div className="mt-4">
          <div className="flex items-baseline justify-between gap-2">
            <h3 className="text-lg font-bold text-gray-900">{pickup.foodType}</h3>
            <span className="text-sm font-bold text-emerald-700 bg-emerald-50 px-2.5 py-0.5 rounded-lg border border-emerald-100 shrink-0">
              {pickup.quantity} {pickup.unit}
            </span>
          </div>
        </div>

        {/* Route Locations */}
        <div className="mt-5 space-y-3 relative pl-6 before:content-[''] before:absolute before:left-2.5 before:top-3 before:bottom-3 before:w-0.5 before:bg-gradient-to-b before:from-emerald-500 before:via-blue-500 before:to-emerald-600">
          {/* Pickup Point */}
          <div className="relative">
            <div className="absolute -left-6 top-0.5 w-5 h-5 rounded-full bg-emerald-100 text-emerald-700 border-2 border-white flex items-center justify-center shadow-xs">
              <BiStore size={12} />
            </div>
            <div>
              <p className="text-xs text-gray-400 font-semibold uppercase tracking-wider">Pickup From (Donor)</p>
              <p className="text-sm font-semibold text-gray-900">{pickup.donorName}</p>
              <p className="text-xs text-gray-500 line-clamp-1">{pickup.donorAddress}</p>
            </div>
          </div>

          {/* Drop Point */}
          <div className="relative pt-1">
            <div className="absolute -left-6 top-1.5 w-5 h-5 rounded-full bg-blue-100 text-blue-700 border-2 border-white flex items-center justify-center shadow-xs">
              <BiBuildingHouse size={12} />
            </div>
            <div>
              <p className="text-xs text-gray-400 font-semibold uppercase tracking-wider">Deliver To (NGO)</p>
              <p className="text-sm font-semibold text-gray-900">{pickup.ngoName}</p>
              <p className="text-xs text-gray-500 line-clamp-1">{pickup.ngoAddress}</p>
            </div>
          </div>
        </div>

        {/* Route Stats & Action */}
        <div className="mt-6 pt-4 border-t border-gray-100 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-4 text-xs sm:text-sm text-gray-600">
            <div className="flex items-center gap-1.5">
              <BiNavigation className="text-emerald-600" size={16} />
              <span className="font-semibold text-gray-900">{pickup.totalDistance}</span> total
            </div>
            <span className="text-gray-300">•</span>
            <div className="flex items-center gap-1.5">
              <BiTimeFive className="text-emerald-600" size={16} />
              <span className="font-semibold text-gray-900">{pickup.estimatedTime}</span> est.
            </div>
          </div>

          <Link
            to="/volunteer/active"
            className="inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm shadow-sm hover:shadow transition-all group"
          >
            <span>{isPickedUp ? 'Continue Delivery' : 'Start / Continue Pickup'}</span>
            <BiRightArrowAlt size={18} className="group-hover:translate-x-0.5 transition-transform" />
          </Link>
        </div>
      </div>
    </Card>
  );
};

export default AssignedPickupCard;
```

---

### `src/components/volunteer/AvailabilityToggle.jsx`

- **Layer / Category:** Volunteer Portal
- **What It Does:** Prominent online/offline switch allowing volunteers to toggle active status with animated pulse indicators and status explanations.
- **Why It Exists & Design Decisions:** Critical for the dispatch engine: ensures nearest-neighbor algorithms only route orders to active, willing couriers.

```jsx
import React from 'react';
import { BiCheckCircle, BiMoon } from 'react-icons/bi';

const AvailabilityToggle = ({ isAvailable, onToggle, disabled = false }) => {
  return (
    <div
      className={`rounded-2xl border p-4 sm:p-5 transition-all duration-300 shadow-xs ${
        isAvailable
          ? 'bg-gradient-to-r from-emerald-50/90 to-primary-50/80 border-emerald-300/80 shadow-emerald-500/5'
          : 'bg-gray-50 border-gray-200'
      }`}
    >
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        {/* Status info */}
        <div className="flex items-start sm:items-center gap-3.5">
          <div
            className={`w-11 h-11 rounded-xl flex items-center justify-center shrink-0 transition-colors ${
              isAvailable
                ? 'bg-emerald-600 text-white shadow-sm ring-4 ring-emerald-100'
                : 'bg-gray-200 text-gray-500'
            }`}
          >
            {isAvailable ? <BiCheckCircle size={24} /> : <BiMoon size={22} />}
          </div>

          <div>
            <div className="flex items-center gap-2">
              <span
                className={`inline-flex items-center gap-1.5 text-xs uppercase font-bold tracking-wider px-2.5 py-0.5 rounded-full ${
                  isAvailable
                    ? 'bg-emerald-100 text-emerald-800'
                    : 'bg-gray-200 text-gray-700'
                }`}
              >
                {isAvailable && (
                  <span className="relative flex h-2 w-2">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                  </span>
                )}
                {isAvailable ? 'Status: Active & Available' : 'Status: Offline / Paused'}
              </span>
            </div>

            <h3 className="text-base sm:text-lg font-bold text-gray-900 mt-1">
              {isAvailable ? 'Ready for Nearest Pickup' : 'Deliveries Paused'}
            </h3>
            <p className="text-xs sm:text-sm text-gray-500">
              {isAvailable
                ? 'Automated nearest-neighbor algorithm will dispatch matching rescue pickups to you.'
                : 'You will not receive any new pickup assignments until you go online.'}
            </p>
          </div>
        </div>

        {/* Toggle Switch */}
        <div className="flex items-center justify-between sm:justify-end gap-3 pt-2 sm:pt-0 border-t sm:border-t-0 border-gray-200/60">
          <span className="text-xs font-semibold text-gray-600 sm:hidden">
            {isAvailable ? 'Turn Offline' : 'Go Online'}
          </span>

          <button
            type="button"
            role="switch"
            aria-checked={isAvailable}
            disabled={disabled}
            onClick={onToggle}
            className={`relative inline-flex h-8 w-14 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:ring-offset-2 ${
              isAvailable ? 'bg-emerald-600' : 'bg-gray-300'
            } ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
          >
            <span className="sr-only">Toggle volunteer availability</span>
            <span
              className={`pointer-events-none inline-block h-7 w-7 transform rounded-full bg-white shadow-md ring-0 transition duration-200 ease-in-out ${
                isAvailable ? 'translate-x-6' : 'translate-x-0'
              }`}
            />
          </button>
        </div>
      </div>
    </div>
  );
};

export default AvailabilityToggle;
```

---

### `src/components/volunteer/DeliveryStepper.jsx`

- **Layer / Category:** Volunteer Portal
- **What It Does:** Visual multi-step progress bar showing delivery phases (Assigned -> Picked Up -> Delivered) with animated connectors and icons.
- **Why It Exists & Design Decisions:** Keeps the courier and platform synchronized on the exact physical milestone of the food rescue mission.

```jsx
import React from 'react';
import { BiCheck, BiClipboard, BiPackage, BiBuildingHouse } from 'react-icons/bi';

const DeliveryStepper = ({ currentStage = 'ASSIGNED' }) => {
  const steps = [
    {
      id: 'ASSIGNED',
      name: 'Assigned',
      description: 'Accepted & routed',
      icon: BiClipboard,
      order: 1
    },
    {
      id: 'PICKED_UP',
      name: 'Picked Up',
      description: 'Collected from donor',
      icon: BiPackage,
      order: 2
    },
    {
      id: 'DELIVERED',
      name: 'Delivered',
      description: 'Received by NGO',
      icon: BiBuildingHouse,
      order: 3
    }
  ];

  const getStageOrder = (stage) => {
    switch (stage) {
      case 'ASSIGNED': return 1;
      case 'PICKED_UP': return 2;
      case 'DELIVERED': return 3;
      default: return 1;
    }
  };

  const activeOrder = getStageOrder(currentStage);

  return (
    <div className="w-full bg-white rounded-2xl border border-gray-100 p-4 sm:p-6 shadow-sm">
      <div className="relative flex items-center justify-between">
        {/* Background Connecting Lines */}
        <div className="absolute left-6 right-6 top-5 -translate-y-1/2 h-1 bg-gray-200 -z-0">
          <div
            className="h-full bg-emerald-500 transition-all duration-500"
            style={{
              width: activeOrder === 1 ? '0%' : activeOrder === 2 ? '50%' : '100%'
            }}
          />
        </div>

        {/* Step Items */}
        {steps.map((step) => {
          const isCompleted = activeOrder > step.order;
          const isCurrent = activeOrder === step.order;
          const IconComponent = step.icon;

          return (
            <div key={step.id} className="relative z-10 flex flex-col items-center text-center">
              {/* Circle Marker */}
              <div
                className={`w-10 h-10 sm:w-11 sm:h-11 rounded-full flex items-center justify-center transition-all duration-300 font-bold ${
                  isCompleted
                    ? 'bg-emerald-600 text-white shadow-sm'
                    : isCurrent
                    ? 'bg-emerald-500 text-white ring-4 ring-emerald-100 shadow-md shadow-emerald-500/20'
                    : 'bg-white border-2 border-gray-300 text-gray-400'
                }`}
              >
                {isCompleted ? (
                  <BiCheck size={22} />
                ) : (
                  <IconComponent size={20} />
                )}
              </div>

              {/* Step Labels */}
              <div className="mt-2.5 max-w-[90px] sm:max-w-none">
                <p
                  className={`text-xs sm:text-sm font-bold tracking-tight ${
                    isCurrent
                      ? 'text-emerald-700'
                      : isCompleted
                      ? 'text-gray-900'
                      : 'text-gray-400'
                  }`}
                >
                  {step.name}
                </p>
                <p className="text-[11px] text-gray-400 hidden sm:block mt-0.5">
                  {step.description}
                </p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default DeliveryStepper;
```

---

### `src/components/volunteer/MapView.jsx`

- **Layer / Category:** Volunteer Portal
- **What It Does:** Interactive cartographic visualization simulating GPS navigation with route gradient polyline, waypoints (Volunteer, Donor, NGO), and camera focus toggles.
- **Why It Exists & Design Decisions:** Simulates live route guidance with clean Leaflet/Google Maps swappable interface without requiring external API keys during development.

```jsx
import React, { useState } from 'react';
import { BiNavigation, BiStore, BiBuildingHouse, BiLayer } from 'react-icons/bi';

// ============================================================================
// MapView Component (Placeholder)
// ----------------------------------------------------------------------------
// TODO: Replace this placeholder component with Google Maps (@react-google-maps/api)
// or Leaflet (react-leaflet) when integrating live GPS coordinates.
// Expected Props:
// - volunteerLocation: { lat, lng, label }
// - donorLocation: { lat, lng, name, address }
// - ngoLocation: { lat, lng, name, address }
// - activeStep: 'ASSIGNED' | 'PICKED_UP' | 'DELIVERED'
// ============================================================================

const MapView = ({ pickup, className = '' }) => {
  const [activeFocus, setActiveFocus] = useState('all'); // 'all' | 'donor' | 'ngo'

  const donorName = pickup?.donorName || 'Donor Location';
  const ngoName = pickup?.ngoName || 'NGO Location';
  const totalDistance = pickup?.totalDistance || '5.2 km';
  const eta = pickup?.estimatedTime || '22 mins';
  const stage = pickup?.stage || 'ASSIGNED';

  return (
    <div className={`relative w-full rounded-2xl overflow-hidden border border-gray-200/80 bg-slate-900 shadow-inner select-none ${className}`}>
      {/* Visual Map Canvas / Grid Representation */}
      <div className="relative w-full h-80 sm:h-96 bg-gradient-to-br from-slate-900 via-slate-800 to-emerald-950/40 overflow-hidden">
        {/* Cartographic Grid Lines */}
        <div 
          className="absolute inset-0 opacity-20"
          style={{
            backgroundImage: `
              linear-gradient(to right, #38bdf8 1px, transparent 1px),
              linear-gradient(to bottom, #38bdf8 1px, transparent 1px)
            `,
            backgroundSize: '40px 40px'
          }}
        />

        {/* Stylized Simulated Road Arteries */}
        <svg className="absolute inset-0 w-full h-full" xmlns="http://www.w3.org/2000/svg">
          <defs>
            {/* Gradient for route flow */}
            <linearGradient id="routeGradient" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#38bdf8" />
              <stop offset="45%" stopColor="#10b981" />
              <stop offset="100%" stopColor="#6366f1" />
            </linearGradient>

            {/* Glowing filter */}
            <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="3" result="blur" />
              <feComposite in="SourceGraphic" in2="blur" operator="over" />
            </filter>
          </defs>

          {/* Background Secondary Roads (Faint) */}
          <path d="M 0 60 Q 200 120 400 90 T 800 150" stroke="#334155" strokeWidth="6" fill="none" opacity="0.4" />
          <path d="M 120 0 Q 180 200 300 380" stroke="#334155" strokeWidth="5" fill="none" opacity="0.4" />
          <path d="M 280 400 Q 420 220 700 200" stroke="#334155" strokeWidth="4" fill="none" opacity="0.3" />

          {/* Primary Route Path (Volunteer -> Donor -> NGO) */}
          {/* Base glow track */}
          <path
            d="M 15% 75% Q 30% 35% 50% 30% T 85% 65%"
            stroke="#10b981"
            strokeWidth="5"
            strokeLinecap="round"
            fill="none"
            opacity="0.3"
            filter="url(#glow)"
          />

          {/* Animated active navigation line */}
          <path
            d="M 15% 75% Q 30% 35% 50% 30% T 85% 65%"
            stroke="url(#routeGradient)"
            strokeWidth="4"
            strokeLinecap="round"
            strokeDasharray="8 6"
            className="animate-pulse"
            fill="none"
          />
        </svg>

        {/* Pin 1: Volunteer Location (Start) */}
        <div
          className={`absolute transform -translate-x-1/2 -translate-y-1/2 transition-all duration-300 ${
            activeFocus === 'donor' || activeFocus === 'ngo' ? 'opacity-40 scale-90' : 'opacity-100 scale-100'
          }`}
          style={{ left: '15%', top: '75%' }}
        >
          <div className="relative group cursor-pointer">
            <span className="absolute -inset-2 rounded-full bg-cyan-400 opacity-30 animate-ping"></span>
            <div className="relative w-10 h-10 rounded-full bg-cyan-500 border-2 border-white shadow-lg shadow-cyan-500/50 flex items-center justify-center text-white">
              <BiNavigation size={18} className="transform rotate-45" />
            </div>
            {/* Tooltip Card */}
            <div className="absolute left-1/2 -translate-x-1/2 -top-12 bg-slate-900/90 text-white text-[11px] font-semibold px-2.5 py-1 rounded-md shadow-md whitespace-nowrap border border-slate-700 pointer-events-none">
              🚴 Volunteer (You)
            </div>
          </div>
        </div>

        {/* Pin 2: Donor Pickup (Midpoint) */}
        <div
          className={`absolute transform -translate-x-1/2 -translate-y-1/2 transition-all duration-300 ${
            activeFocus === 'ngo' ? 'opacity-40 scale-90' : 'opacity-100 scale-100'
          }`}
          style={{ left: '50%', top: '30%' }}
        >
          <div className="relative group cursor-pointer" onClick={() => setActiveFocus('donor')}>
            <span className="absolute -inset-2.5 rounded-full bg-emerald-400 opacity-30 animate-pulse"></span>
            <div className={`relative w-11 h-11 rounded-full border-2 border-white shadow-lg flex items-center justify-center text-white ${
              stage === 'ASSIGNED' ? 'bg-emerald-500 shadow-emerald-500/50' : 'bg-emerald-700'
            }`}>
              <BiStore size={20} />
            </div>
            {/* Tooltip Card */}
            <div className="absolute left-1/2 -translate-x-1/2 -top-16 bg-slate-900/95 text-white text-xs px-3 py-1.5 rounded-lg shadow-xl whitespace-nowrap border border-emerald-500/40 text-center pointer-events-none">
              <span className="text-[10px] text-emerald-400 font-bold block uppercase tracking-wider">Waypoint 1: Pickup</span>
              <span className="font-semibold text-gray-100">{donorName}</span>
            </div>
          </div>
        </div>

        {/* Pin 3: Drop NGO (Endpoint) */}
        <div
          className={`absolute transform -translate-x-1/2 -translate-y-1/2 transition-all duration-300 ${
            activeFocus === 'donor' ? 'opacity-40 scale-90' : 'opacity-100 scale-100'
          }`}
          style={{ left: '85%', top: '65%' }}
        >
          <div className="relative group cursor-pointer" onClick={() => setActiveFocus('ngo')}>
            <span className="absolute -inset-2 rounded-full bg-indigo-400 opacity-25"></span>
            <div className={`relative w-11 h-11 rounded-full border-2 border-white shadow-lg flex items-center justify-center text-white ${
              stage === 'PICKED_UP' ? 'bg-indigo-600 shadow-indigo-500/50 ring-4 ring-indigo-400/30' : 'bg-indigo-500'
            }`}>
              <BiBuildingHouse size={20} />
            </div>
            {/* Tooltip Card */}
            <div className="absolute left-1/2 -translate-x-1/2 -top-16 bg-slate-900/95 text-white text-xs px-3 py-1.5 rounded-lg shadow-xl whitespace-nowrap border border-indigo-500/40 text-center pointer-events-none">
              <span className="text-[10px] text-indigo-400 font-bold block uppercase tracking-wider">Waypoint 2: Dropoff</span>
              <span className="font-semibold text-gray-100">{ngoName}</span>
            </div>
          </div>
        </div>

        {/* Top-Left Floating Badge (Live Route Info) */}
        <div className="absolute top-4 left-4 z-10">
          <div className="bg-slate-900/85 backdrop-blur-md border border-slate-700/80 rounded-xl px-3.5 py-2 shadow-lg text-white flex items-center gap-2.5">
            <span className="relative flex h-2.5 w-2.5">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
            </span>
            <div>
              <p className="text-[10px] text-emerald-400 font-bold uppercase tracking-wider">Live Route Guidance</p>
              <p className="text-xs font-semibold text-gray-200">
                {totalDistance} total • {eta} ETA
              </p>
            </div>
          </div>
        </div>

        {/* Top-Right Swappable Map Notice & Tools */}
        <div className="absolute top-4 right-4 z-10 flex flex-col items-end gap-2">
          <div className="bg-black/60 backdrop-blur-md border border-white/10 rounded-lg px-2.5 py-1 text-[10px] text-gray-300 font-mono flex items-center gap-1.5 shadow-sm">
            <BiLayer size={13} className="text-emerald-400" />
            <span>Placeholder Map • Swappable for Leaflet / Google Maps</span>
          </div>

          <div className="bg-slate-900/80 backdrop-blur-md border border-slate-700 rounded-lg p-1 flex gap-1 shadow-md">
            <button
              type="button"
              onClick={() => setActiveFocus('all')}
              className={`px-2 py-1 text-[11px] font-medium rounded transition-colors ${
                activeFocus === 'all' ? 'bg-emerald-600 text-white' : 'text-gray-300 hover:text-white'
              }`}
              title="Overview of complete route"
            >
              Route
            </button>
            <button
              type="button"
              onClick={() => setActiveFocus('donor')}
              className={`px-2 py-1 text-[11px] font-medium rounded transition-colors ${
                activeFocus === 'donor' ? 'bg-emerald-600 text-white' : 'text-gray-300 hover:text-white'
              }`}
              title="Focus on Donor pickup point"
            >
              Pickup
            </button>
            <button
              type="button"
              onClick={() => setActiveFocus('ngo')}
              className={`px-2 py-1 text-[11px] font-medium rounded transition-colors ${
                activeFocus === 'ngo' ? 'bg-emerald-600 text-white' : 'text-gray-300 hover:text-white'
              }`}
              title="Focus on NGO dropoff point"
            >
              Drop
            </button>
          </div>
        </div>

        {/* Bottom Floating Legend Bar */}
        <div className="absolute bottom-3 inset-x-3 sm:inset-x-auto sm:left-4 z-10">
          <div className="bg-slate-900/90 backdrop-blur-md border border-slate-700/80 rounded-xl px-3 py-2 shadow-lg flex items-center justify-between sm:justify-start gap-4 text-xs text-gray-300">
            <div className="flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-cyan-400"></span>
              <span>You</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
              <span className="line-clamp-1">{donorName}</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-indigo-500"></span>
              <span className="line-clamp-1">{ngoName}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MapView;
```

---

### `src/components/volunteer/PickupRequestModal.jsx`

- **Layer / Category:** Volunteer Portal
- **What It Does:** Interactive modal alert popping up when a nearest-neighbor automated assignment is dispatched, showing route details, urgency, and accept/decline buttons.
- **Why It Exists & Design Decisions:** Emulates modern courier dispatch (e.g. Uber/DoorDash) where drivers have immediate notification and agency to accept rescue missions.

```jsx
import React from 'react';
import { BiNavigation, BiStore, BiBuildingHouse, BiCheck, BiX, BiTimeFive, BiRadar } from 'react-icons/bi';
import UrgencyBadge from '../ngo/UrgencyBadge';

const PickupRequestModal = ({
  assignment,
  onAccept,
  onDecline,
  isLoading = false
}) => {
  if (!assignment) return null;

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      {/* Backdrop */}
      <div 
        className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs transition-opacity animate-in fade-in duration-200"
        onClick={() => !isLoading && onDecline?.()}
      />

      <div className="flex min-h-full items-center justify-center p-4 text-center sm:p-0">
        <div className="relative transform overflow-hidden rounded-2xl bg-white text-left shadow-2xl transition-all sm:my-8 sm:w-full sm:max-w-lg border border-emerald-100 animate-in zoom-in-95 duration-200">
          
          {/* Top Banner */}
          <div className="bg-gradient-to-r from-emerald-600 via-teal-600 to-emerald-700 px-6 py-4 text-white">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className="p-2 bg-white/20 rounded-lg backdrop-blur-xs">
                  <BiRadar size={22} className="animate-spin text-emerald-200" style={{ animationDuration: '4s' }} />
                </div>
                <div>
                  <h3 className="text-base font-bold text-white leading-tight">
                    New Nearest Pickup Assigned!
                  </h3>
                  <p className="text-xs text-emerald-100">
                    Automated nearest-neighbor dispatch match
                  </p>
                </div>
              </div>

              <UrgencyBadge urgency={assignment.urgency} />
            </div>
          </div>

          <div className="p-6 space-y-4">
            {/* Food item highlight */}
            <div className="bg-emerald-50/70 border border-emerald-200/60 rounded-xl p-4 flex items-center justify-between gap-3">
              <div>
                <p className="text-xs font-semibold text-emerald-800 uppercase tracking-wide">Rescue Item</p>
                <h4 className="text-base font-bold text-gray-900 mt-0.5">{assignment.foodType}</h4>
              </div>
              <span className="text-sm font-extrabold text-emerald-800 bg-white px-3 py-1.5 rounded-lg border border-emerald-200 shadow-xs">
                {assignment.quantity} {assignment.unit}
              </span>
            </div>

            {/* Route waypoints */}
            <div className="space-y-3 relative pl-6 before:content-[''] before:absolute before:left-2.5 before:top-3 before:bottom-3 before:w-0.5 before:bg-gradient-to-b before:from-emerald-500 before:to-blue-500">
              {/* Pickup Point */}
              <div className="relative">
                <div className="absolute -left-6 top-0.5 w-5 h-5 rounded-full bg-emerald-100 text-emerald-700 border-2 border-white flex items-center justify-center shadow-xs">
                  <BiStore size={12} />
                </div>
                <div>
                  <div className="flex items-center justify-between">
                    <p className="text-xs text-gray-400 font-semibold uppercase tracking-wider">Pickup From (Donor)</p>
                    <span className="text-xs font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">
                      {assignment.volunteerDistanceToDonor} away
                    </span>
                  </div>
                  <p className="text-sm font-bold text-gray-900">{assignment.donorName}</p>
                  <p className="text-xs text-gray-500 line-clamp-1">{assignment.donorAddress}</p>
                </div>
              </div>

              {/* Drop NGO */}
              <div className="relative pt-1">
                <div className="absolute -left-6 top-1.5 w-5 h-5 rounded-full bg-blue-100 text-blue-700 border-2 border-white flex items-center justify-center shadow-xs">
                  <BiBuildingHouse size={12} />
                </div>
                <div>
                  <div className="flex items-center justify-between">
                    <p className="text-xs text-gray-400 font-semibold uppercase tracking-wider">Drop Off To (NGO)</p>
                    <span className="text-xs font-bold text-blue-700 bg-blue-50 px-2 py-0.5 rounded">
                      {assignment.donorToNgoDistance} leg
                    </span>
                  </div>
                  <p className="text-sm font-bold text-gray-900">{assignment.ngoName}</p>
                  <p className="text-xs text-gray-500 line-clamp-1">{assignment.ngoAddress}</p>
                </div>
              </div>
            </div>

            {/* Quick Metrics */}
            <div className="grid grid-cols-2 gap-3 pt-2">
              <div className="bg-gray-50 rounded-xl p-3 border border-gray-100 flex items-center gap-2.5">
                <BiNavigation className="text-emerald-600" size={18} />
                <div>
                  <p className="text-[11px] text-gray-500">Total Route</p>
                  <p className="text-sm font-bold text-gray-900">{assignment.totalDistance}</p>
                </div>
              </div>

              <div className="bg-gray-50 rounded-xl p-3 border border-gray-100 flex items-center gap-2.5">
                <BiTimeFive className="text-blue-600" size={18} />
                <div>
                  <p className="text-[11px] text-gray-500">Est. Duration</p>
                  <p className="text-sm font-bold text-gray-900">{assignment.estimatedTime}</p>
                </div>
              </div>
            </div>

            <p className="text-xs text-gray-500 text-center italic pt-1">
              Tap Accept to claim this pickup and begin turn-by-turn navigation.
            </p>
          </div>

          {/* Action Buttons */}
          <div className="bg-gray-50/80 px-6 py-4 border-t border-gray-100 flex flex-col-reverse sm:flex-row sm:items-center sm:justify-end gap-3">
            <button
              type="button"
              disabled={isLoading}
              onClick={onDecline}
              className="w-full sm:w-auto px-5 py-2.5 rounded-xl border border-gray-300 bg-white text-gray-700 hover:bg-gray-50 font-semibold text-sm transition-colors flex items-center justify-center gap-2"
            >
              <BiX size={18} />
              Decline Assignment
            </button>

            <button
              type="button"
              disabled={isLoading}
              onClick={() => onAccept?.(assignment)}
              className="w-full sm:w-auto px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-md shadow-emerald-600/20 hover:shadow-lg transition-all flex items-center justify-center gap-2"
            >
              <BiCheck size={20} />
              {isLoading ? 'Accepting...' : 'Accept Pickup'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PickupRequestModal;
```

---

### `src/components/volunteer/RouteSummaryCard.jsx`

- **Layer / Category:** Volunteer Portal
- **What It Does:** Structured card detailing route distance, duration, turn-by-turn instructions for both legs (Head to Donor, Deliver to NGO), and special handling notes.
- **Why It Exists & Design Decisions:** Provides courier with clear operational instructions, contact names, and packaging precautions.

```jsx
import React from 'react';
import { BiNavigation, BiTimeFive, BiStore, BiBuildingHouse, BiCheck, BiInfoCircle } from 'react-icons/bi';
import Card from '../common/Card';

const RouteSummaryCard = ({ pickup }) => {
  if (!pickup) return null;

  const currentStep = pickup.stage === 'DELIVERED' ? 3 : pickup.stage === 'PICKED_UP' ? 2 : 1;

  return (
    <Card className="p-5 sm:p-6 shadow-sm border border-gray-100">
      <div className="flex items-center justify-between pb-4 border-b border-gray-100">
        <div>
          <h3 className="text-base font-bold text-gray-900">Optimized Route Summary</h3>
          <p className="text-xs text-gray-500">Nearest-neighbor shortest path dispatch</p>
        </div>
        <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
          AI Routed
        </span>
      </div>

      {/* Metric Badges */}
      <div className="grid grid-cols-2 gap-3 mt-4">
        <div className="bg-emerald-50/80 border border-emerald-100 rounded-xl p-3 flex items-center gap-3">
          <div className="p-2 bg-emerald-100 text-emerald-700 rounded-lg shrink-0">
            <BiNavigation size={20} />
          </div>
          <div>
            <p className="text-xs text-emerald-800 font-medium">Total Distance</p>
            <p className="text-lg font-bold text-emerald-950">{pickup.totalDistance}</p>
          </div>
        </div>

        <div className="bg-blue-50/80 border border-blue-100 rounded-xl p-3 flex items-center gap-3">
          <div className="p-2 bg-blue-100 text-blue-700 rounded-lg shrink-0">
            <BiTimeFive size={20} />
          </div>
          <div>
            <p className="text-xs text-blue-800 font-medium">Estimated Time</p>
            <p className="text-lg font-bold text-blue-950">{pickup.estimatedTime}</p>
          </div>
        </div>
      </div>

      {/* Ordered Route Steps */}
      <div className="mt-6">
        <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">
          Turn-by-Turn Waypoints
        </h4>

        <div className="space-y-4 relative before:content-[''] before:absolute before:left-4 before:top-4 before:bottom-4 before:w-0.5 before:bg-gray-200">
          {/* Step 1: Head to Donor */}
          <div className="flex items-start gap-4 relative">
            <div
              className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 z-10 text-xs font-bold transition-colors ${
                currentStep > 1
                  ? 'bg-emerald-600 text-white'
                  : 'bg-emerald-100 text-emerald-800 ring-4 ring-emerald-50'
              }`}
            >
              {currentStep > 1 ? <BiCheck size={18} /> : '1'}
            </div>
            <div className="flex-1 bg-gray-50/80 rounded-xl p-3.5 border border-gray-100">
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-1.5">
                  <BiStore className="text-emerald-600" size={16} />
                  <p className="text-sm font-bold text-gray-900">Head to Donor (Pickup)</p>
                </div>
                <span className="text-xs font-semibold text-emerald-700 bg-white px-2 py-0.5 rounded border border-gray-200">
                  {pickup.volunteerDistanceToDonor}
                </span>
              </div>
              <p className="text-xs font-medium text-gray-700 mt-1">{pickup.donorName}</p>
              <p className="text-xs text-gray-500 mt-0.5">{pickup.donorAddress}</p>
              <p className="text-xs text-emerald-800 bg-emerald-50/90 rounded-md p-2 mt-2 border border-emerald-100 font-medium">
                📦 {pickup.routeSteps?.[0]?.instruction || `Collect ${pickup.quantity} ${pickup.unit} of ${pickup.foodType}`}
              </p>
            </div>
          </div>

          {/* Step 2: Deliver to NGO */}
          <div className="flex items-start gap-4 relative">
            <div
              className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 z-10 text-xs font-bold transition-colors ${
                currentStep === 3
                  ? 'bg-emerald-600 text-white'
                  : currentStep === 2
                  ? 'bg-blue-600 text-white ring-4 ring-blue-50'
                  : 'bg-gray-200 text-gray-600'
              }`}
            >
              {currentStep === 3 ? <BiCheck size={18} /> : '2'}
            </div>
            <div className="flex-1 bg-gray-50/80 rounded-xl p-3.5 border border-gray-100">
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-1.5">
                  <BiBuildingHouse className="text-blue-600" size={16} />
                  <p className="text-sm font-bold text-gray-900">Deliver to NGO (Dropoff)</p>
                </div>
                <span className="text-xs font-semibold text-blue-700 bg-white px-2 py-0.5 rounded border border-gray-200">
                  {pickup.donorToNgoDistance}
                </span>
              </div>
              <p className="text-xs font-medium text-gray-700 mt-1">{pickup.ngoName}</p>
              <p className="text-xs text-gray-500 mt-0.5">{pickup.ngoAddress}</p>
              <p className="text-xs text-blue-800 bg-blue-50/90 rounded-md p-2 mt-2 border border-blue-100 font-medium">
                🤝 {pickup.routeSteps?.[1]?.instruction || `Deliver ${pickup.foodType} to reception team`}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Special Handling Notes */}
      {pickup.notes && (
        <div className="mt-5 p-3 rounded-xl bg-amber-50/80 border border-amber-200 text-xs text-amber-900 flex items-start gap-2.5">
          <BiInfoCircle className="text-amber-600 shrink-0 mt-0.5" size={16} />
          <div>
            <span className="font-semibold">Special Instructions: </span>
            <span>{pickup.notes}</span>
          </div>
        </div>
      )}
    </Card>
  );
};

export default RouteSummaryCard;
```

---

### `src/components/volunteer/VolunteerNavbar.jsx`

- **Layer / Category:** Volunteer Portal
- **What It Does:** Header component for Volunteer portal with portal switcher pills, courier name, rating badge (★ 4.92), and vehicle type.
- **Why It Exists & Design Decisions:** Reinforces volunteer identity, gamification stats, and navigation control.

```jsx
import React from 'react';
import { NavLink } from 'react-router-dom';
import { BiMenu, BiBell, BiCycling } from 'react-icons/bi';
import { MOCK_VOLUNTEER } from '../../services/volunteerService';

const VolunteerNavbar = ({ onMenuClick }) => {
  return (
    <header className="bg-white border-b border-gray-200 h-16 flex items-center justify-between px-4 sm:px-6 sticky top-0 z-20">
      <div className="flex items-center gap-3">
        <button
          onClick={onMenuClick}
          className="text-gray-500 hover:text-gray-700 focus:outline-none p-2 -ml-2 md:hidden"
          aria-label="Open sidebar menu"
        >
          <BiMenu size={24} />
        </button>

        <h1 className="text-xl font-bold bg-gradient-to-r from-emerald-600 to-teal-600 bg-clip-text text-transparent md:hidden">
          ResQ
        </h1>

        {/* Quick Portal Switcher Pills */}
        <div className="flex items-center bg-gray-100/90 p-1 rounded-xl text-xs font-semibold overflow-x-auto">
          <NavLink
            to="/donor"
            className={({ isActive }) =>
              `px-2.5 sm:px-3 py-1.5 rounded-lg whitespace-nowrap transition-all ${
                isActive
                  ? 'bg-white text-primary-700 shadow-xs'
                  : 'text-gray-500 hover:text-gray-800'
              }`
            }
          >
            🌱 Donor
          </NavLink>
          <NavLink
            to="/ngo"
            className={({ isActive }) =>
              `px-2.5 sm:px-3 py-1.5 rounded-lg whitespace-nowrap transition-all ${
                isActive
                  ? 'bg-white text-blue-700 shadow-xs'
                  : 'text-gray-500 hover:text-gray-800'
              }`
            }
          >
            🏢 NGO
          </NavLink>
          <NavLink
            to="/volunteer"
            className={({ isActive }) =>
              `px-2.5 sm:px-3 py-1.5 rounded-lg whitespace-nowrap transition-all ${
                isActive
                  ? 'bg-white text-emerald-700 shadow-xs font-bold'
                  : 'text-gray-500 hover:text-gray-800'
              }`
            }
          >
            🚴 Volunteer
          </NavLink>
        </div>
      </div>

      <div className="flex items-center gap-3 sm:gap-4">
        <button
          className="relative p-2 text-gray-400 hover:text-gray-600 transition-colors"
          title="Notifications"
          aria-label="View notifications"
        >
          <BiBell size={22} />
          <span className="absolute top-1.5 right-1.5 block h-2 w-2 rounded-full bg-emerald-500 ring-2 ring-white"></span>
        </button>

        <div className="flex items-center gap-3 pl-3 sm:pl-4 border-l border-gray-200">
          <div className="hidden sm:block text-right">
            <p className="text-sm font-semibold text-gray-900 leading-tight">{MOCK_VOLUNTEER.name}</p>
            <p className="text-xs text-emerald-600 font-medium">Verified Volunteer • ★ {MOCK_VOLUNTEER.rating}</p>
          </div>
          <div className="h-9 w-9 rounded-full bg-emerald-100 flex items-center justify-center text-emerald-700 font-bold shadow-xs border border-emerald-200">
            <BiCycling size={20} />
          </div>
        </div>
      </div>
    </header>
  );
};

export default VolunteerNavbar;
```

---

### `src/pages/volunteer/VolunteerDashboard.jsx`

- **Layer / Category:** Volunteer Portal
- **What It Does:** Central courier hub with availability toggle, rescue impact metrics (Completed, Distance km, Active), active mission card, simulation dispatch button, and popup modal.
- **Why It Exists & Design Decisions:** Primary interface for volunteers to go online, receive automated nearest-neighbor assignments, and launch delivery navigation.

```jsx
import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  BiCheckShield,
  BiTrendingUp,
  BiNavigation,
  BiRadar,
  BiChevronRight,
  BiPackage,
  BiHistory,
  BiInfoCircle
} from 'react-icons/bi';
import Card from '../../components/common/Card';
import AvailabilityToggle from '../../components/volunteer/AvailabilityToggle';
import AssignedPickupCard from '../../components/volunteer/AssignedPickupCard';
import PickupRequestModal from '../../components/volunteer/PickupRequestModal';
import { useVolunteerPickups } from '../../hooks/useVolunteerPickups';

const VolunteerDashboard = () => {
  const {
    profile,
    isAvailable,
    stats,
    activePickup,
    incomingAssignment,
    isLoading,
    actionLoading,
    toggleAvailability,
    simulateNewAssignment,
    acceptAssignment,
    declineAssignment
  } = useVolunteerPickups();

  const [notificationMsg, setNotificationMsg] = useState(null);

  const handleSimulate = () => {
    if (!isAvailable) {
      setNotificationMsg('Please toggle Availability to "Available" first so the algorithm can assign deliveries.');
      setTimeout(() => setNotificationMsg(null), 4000);
      return;
    }
    const res = simulateNewAssignment();
    if (!res.success) {
      setNotificationMsg(res.reason);
      setTimeout(() => setNotificationMsg(null), 4000);
    }
  };

  if (isLoading || !profile) {
    return (
      <div className="flex justify-center items-center py-24">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-emerald-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-in fade-in duration-300 pb-12">
      {/* Toast Notification Alert */}
      {notificationMsg && (
        <div className="p-3.5 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-sm flex items-center gap-2.5 animate-in slide-in-from-top-2">
          <BiInfoCircle size={18} className="text-amber-600 shrink-0" />
          <span>{notificationMsg}</span>
        </div>
      )}

      {/* Welcome Header & Dev Simulation Trigger */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl sm:text-3xl font-extrabold text-gray-900">
              Welcome back, {profile.name}!
            </h1>
            <span className="hidden sm:inline-flex text-xs font-semibold px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-800">
              {profile.vehicle}
            </span>
          </div>
          <p className="text-gray-500 text-sm mt-1">
            Nearest-neighbor dispatch is active. Ready to rescue surplus food and feed local communities.
          </p>
        </div>

        {/* Dev Simulation Button */}
        <div className="flex items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={handleSimulate}
            className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-600 hover:to-amber-700 text-white font-bold text-xs uppercase tracking-wider shadow-sm hover:shadow transition-all"
            title="Simulate automated assignment dispatch"
          >
            <BiRadar size={18} />
            <span>Simulate New Assignment</span>
          </button>
        </div>
      </div>

      {/* Prominent Availability Toggle */}
      <AvailabilityToggle
        isAvailable={isAvailable}
        onToggle={toggleAvailability}
        disabled={actionLoading}
      />

      {/* Quick Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 sm:gap-6">
        {/* Deliveries Completed */}
        <Card className="p-5 sm:p-6 bg-emerald-50/70 border-emerald-100/90 shadow-xs">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-emerald-100 text-emerald-700 rounded-xl shrink-0">
              <BiCheckShield size={26} />
            </div>
            <div>
              <p className="text-xs sm:text-sm font-medium text-emerald-800">Deliveries Completed</p>
              <h3 className="text-2xl sm:text-3xl font-extrabold text-emerald-950 mt-0.5">
                {stats.deliveriesCompleted}
              </h3>
            </div>
          </div>
        </Card>

        {/* Distance Covered */}
        <Card className="p-5 sm:p-6 bg-blue-50/70 border-blue-100/90 shadow-xs">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-blue-100 text-blue-700 rounded-xl shrink-0">
              <BiTrendingUp size={26} />
            </div>
            <div>
              <p className="text-xs sm:text-sm font-medium text-blue-800">Distance Covered</p>
              <h3 className="text-2xl sm:text-3xl font-extrabold text-blue-950 mt-0.5">
                {stats.distanceCoveredKm} <span className="text-base font-bold text-blue-700">km</span>
              </h3>
            </div>
          </div>
        </Card>

        {/* Active Pickup (0 or 1) */}
        <Card className={`p-5 sm:p-6 shadow-xs ${
          activePickup 
            ? 'bg-amber-50/70 border-amber-200/90' 
            : 'bg-gray-50/80 border-gray-100'
        }`}>
          <div className="flex items-center gap-4">
            <div className={`p-3 rounded-xl shrink-0 ${
              activePickup 
                ? 'bg-amber-100 text-amber-700' 
                : 'bg-gray-200 text-gray-500'
            }`}>
              <BiNavigation size={26} />
            </div>
            <div>
              <p className={`text-xs sm:text-sm font-medium ${
                activePickup ? 'text-amber-800' : 'text-gray-500'
              }`}>
                Active Pickup
              </p>
              <h3 className={`text-2xl sm:text-3xl font-extrabold mt-0.5 ${
                activePickup ? 'text-amber-950' : 'text-gray-700'
              }`}>
                {activePickup ? 1 : 0}
              </h3>
            </div>
          </div>
        </Card>
      </div>

      {/* Active Pickup Section */}
      <div className="pt-2">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <h2 className="text-lg sm:text-xl font-bold text-gray-900">Current Task</h2>
            {activePickup && (
              <span className="relative flex h-2.5 w-2.5">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
              </span>
            )}
          </div>

          <Link
            to="/volunteer/history"
            className="text-emerald-700 hover:text-emerald-800 font-semibold text-xs sm:text-sm flex items-center gap-1"
          >
            <BiHistory size={16} />
            <span>Delivery History</span>
            <BiChevronRight size={18} />
          </Link>
        </div>

        {activePickup ? (
          <AssignedPickupCard pickup={activePickup} />
        ) : (
          <Card className="p-8 sm:p-12 text-center border-dashed border-2 border-gray-200 bg-white">
            <div className="w-14 h-14 bg-emerald-50 text-emerald-600 rounded-2xl flex items-center justify-center mx-auto mb-4">
              <BiPackage size={30} />
            </div>
            <h3 className="text-base sm:text-lg font-bold text-gray-900">No Active Pickup Assignment</h3>
            <p className="text-xs sm:text-sm text-gray-500 max-w-md mx-auto mt-1.5">
              {isAvailable
                ? 'You are active and online. When an NGO accepts a nearby surplus donation, the nearest-neighbor algorithm will dispatch it directly to your screen.'
                : 'You are currently offline. Turn your availability toggle ON above to receive rescue deliveries.'}
            </p>

            {isAvailable && (
              <button
                type="button"
                onClick={handleSimulate}
                className="mt-5 inline-flex items-center gap-2 px-4 py-2 bg-emerald-50 text-emerald-700 hover:bg-emerald-100 border border-emerald-200 rounded-xl text-xs font-bold transition-colors"
              >
                <BiRadar size={16} />
                Test Dispatch (Simulate Assignment)
              </button>
            )}
          </Card>
        )}
      </div>

      {/* How Nearest-Neighbor Assignment Works Banner */}
      <div className="rounded-2xl p-4 sm:p-5 bg-gradient-to-r from-emerald-900 via-teal-950 to-slate-900 text-white shadow-sm">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <div className="w-10 h-10 rounded-xl bg-white/10 flex items-center justify-center text-emerald-300 shrink-0">
              <BiRadar size={22} />
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">Automated Nearest-Neighbor Dispatch</h4>
              <p className="text-xs text-gray-300 mt-0.5">
                When an NGO accepts food, our platform calculates GPS euclidean & road matrix distances to dispatch the nearest active volunteer instantly with no admin delay.
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <span className="text-[11px] font-mono uppercase bg-emerald-500/20 text-emerald-300 px-2.5 py-1 rounded-md border border-emerald-400/30">
              Zero Admin Overhead
            </span>
          </div>
        </div>
      </div>

      {/* Incoming Assignment Modal Popup */}
      <PickupRequestModal
        assignment={incomingAssignment}
        onAccept={acceptAssignment}
        onDecline={declineAssignment}
        isLoading={actionLoading}
      />
    </div>
  );
};

export default VolunteerDashboard;
```

---

### `src/pages/volunteer/ActivePickupPage.jsx`

- **Layer / Category:** Volunteer Portal
- **What It Does:** Active mission cockpit featuring DeliveryStepper, MapView, RouteSummaryCard, tap-to-call donor/NGO cards, stage action buttons, and delivery success celebration modal.
- **Why It Exists & Design Decisions:** Full operational execution screen guiding the courier through pickup, transit, and NGO delivery confirmation.

```jsx
import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  BiPhoneCall,
  BiStore,
  BiBuildingHouse,
  BiCheckCircle,
  BiArrowBack,
  BiPackage,
  BiNavigation,
  BiInfoCircle,
  BiCheck
} from 'react-icons/bi';
import Card from '../../components/common/Card';
import UrgencyBadge from '../../components/ngo/UrgencyBadge';
import DeliveryStepper from '../../components/volunteer/DeliveryStepper';
import MapView from '../../components/volunteer/MapView';
import RouteSummaryCard from '../../components/volunteer/RouteSummaryCard';
import { useVolunteerPickups } from '../../hooks/useVolunteerPickups';

const ActivePickupPage = () => {
  const navigate = useNavigate();
  const {
    activePickup,
    isLoading,
    actionLoading,
    confirmPickup,
    confirmDelivery,
    dismissCompletedDelivery
  } = useVolunteerPickups();

  const [deliverySuccessModal, setDeliverySuccessModal] = useState(false);

  const handleStageAction = async () => {
    if (!activePickup) return;

    if (activePickup.stage === 'ASSIGNED') {
      await confirmPickup();
    } else if (activePickup.stage === 'PICKED_UP') {
      await confirmDelivery();
      setDeliverySuccessModal(true);
    }
  };

  const handleFinishDelivery = async () => {
    await dismissCompletedDelivery();
    setDeliverySuccessModal(false);
    navigate('/volunteer');
  };

  if (isLoading) {
    return (
      <div className="flex justify-center items-center py-24">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-emerald-600"></div>
      </div>
    );
  }

  // Empty state if no active pickup exists
  if (!activePickup) {
    return (
      <div className="py-12 px-4 max-w-xl mx-auto text-center animate-in fade-in">
        <div className="w-16 h-16 bg-emerald-50 text-emerald-600 rounded-2xl flex items-center justify-center mx-auto mb-4">
          <BiNavigation size={32} />
        </div>
        <h2 className="text-2xl font-bold text-gray-900">No Active Pickup in Progress</h2>
        <p className="text-gray-500 text-sm mt-2">
          You currently have no active food rescue assignment. Head over to the dashboard to monitor new incoming tasks or test with a simulated assignment.
        </p>
        <div className="mt-6 flex flex-col sm:flex-row items-center justify-center gap-3">
          <Link
            to="/volunteer"
            className="w-full sm:w-auto px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm shadow-sm transition-colors"
          >
            Go to Volunteer Dashboard
          </Link>
          <Link
            to="/volunteer/history"
            className="w-full sm:w-auto px-5 py-2.5 rounded-xl border border-gray-300 bg-white text-gray-700 hover:bg-gray-50 font-semibold text-sm transition-colors"
          >
            View Past Deliveries
          </Link>
        </div>
      </div>
    );
  }

  const isAssigned = activePickup.stage === 'ASSIGNED';
  const isPickedUp = activePickup.stage === 'PICKED_UP';
  const isDelivered = activePickup.stage === 'DELIVERED';

  return (
    <div className="space-y-6 animate-in fade-in duration-300 pb-16">
      {/* Top Breadcrumb & Task Header */}
      <div>
        <Link
          to="/volunteer"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-700 hover:text-emerald-800 mb-3"
        >
          <BiArrowBack size={16} />
          <span>Back to Dashboard</span>
        </Link>

        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-xs font-bold px-2.5 py-1 rounded-md bg-gray-100 text-gray-800">
                {activePickup.id}
              </span>
              <h1 className="text-xl sm:text-2xl font-extrabold text-gray-900">
                Active Rescue Delivery
              </h1>
              <UrgencyBadge urgency={activePickup.urgency} />
            </div>
            <p className="text-xs sm:text-sm text-gray-500 mt-1">
              Food: <strong className="text-gray-900 font-semibold">{activePickup.foodType}</strong> ({activePickup.quantity} {activePickup.unit})
            </p>
          </div>

          {/* Quick Stage Status */}
          <div className="shrink-0">
            <span className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold uppercase tracking-wider ${
              isDelivered
                ? 'bg-emerald-100 text-emerald-800'
                : isPickedUp
                ? 'bg-blue-100 text-blue-800'
                : 'bg-amber-100 text-amber-800'
            }`}>
              <span className="w-2 h-2 rounded-full bg-current animate-pulse"></span>
              {isDelivered ? 'Delivery Completed' : isPickedUp ? 'En Route to NGO' : 'Heading to Pickup'}
            </span>
          </div>
        </div>
      </div>

      {/* Progress Stepper */}
      <DeliveryStepper currentStage={activePickup.stage} />

      {/* Map View & Route Guidance */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Interactive Map Placeholder */}
        <div className="lg:col-span-2 space-y-4">
          <MapView pickup={activePickup} />

          {/* Dynamic Stage Guidance Notice */}
          <div className={`p-4 rounded-xl border flex items-start gap-3 ${
            isAssigned
              ? 'bg-amber-50/80 border-amber-200 text-amber-900'
              : isPickedUp
              ? 'bg-blue-50/80 border-blue-200 text-blue-900'
              : 'bg-emerald-50/80 border-emerald-200 text-emerald-900'
          }`}>
            <BiInfoCircle size={20} className="shrink-0 mt-0.5" />
            <div className="text-xs sm:text-sm">
              <p className="font-bold">
                {isAssigned
                  ? `Next Step: Drive to ${activePickup.donorName} (${activePickup.volunteerDistanceToDonor})`
                  : isPickedUp
                  ? `Next Step: Deliver collected food to ${activePickup.ngoName} (${activePickup.donorToNgoDistance})`
                  : `Food successfully delivered to ${activePickup.ngoName}!`}
              </p>
              <p className="mt-0.5 opacity-90">
                {isAssigned
                  ? 'Verify items with kitchen staff, pack securely into transport bags, and tap Confirm Pickup.'
                  : isPickedUp
                  ? 'Deliver to the NGO contact person, inspect food state together, and confirm delivery.'
                  : 'Great job! Your delivery has rescued surplus food from going to waste.'}
              </p>
            </div>
          </div>
        </div>

        {/* Right Column: Route Waypoint Details */}
        <div className="space-y-4">
          <RouteSummaryCard pickup={activePickup} />
        </div>
      </div>

      {/* Contact Info Cards (Donor & NGO) with tap-to-call */}
      <div className="space-y-3">
        <h3 className="text-base font-bold text-gray-900">Contact Information (Tap to Call)</h3>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Donor Contact Card */}
          <Card className={`p-4 sm:p-5 border transition-all ${
            isAssigned ? 'border-emerald-300 ring-2 ring-emerald-100 bg-white' : 'border-gray-200 bg-gray-50/70'
          }`}>
            <div className="flex items-start justify-between gap-3">
              <div className="flex items-start gap-3">
                <div className="p-2.5 bg-emerald-100 text-emerald-700 rounded-xl shrink-0">
                  <BiStore size={22} />
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200">
                      Donor (Pickup)
                    </span>
                    {isAssigned && (
                      <span className="text-[10px] font-bold text-amber-700 bg-amber-50 px-2 py-0.5 rounded">
                        Current Destination
                      </span>
                    )}
                  </div>
                  <h4 className="text-base font-bold text-gray-900 mt-1">{activePickup.donorName}</h4>
                  <p className="text-xs text-gray-500 mt-0.5">{activePickup.donorAddress}</p>
                  <p className="text-xs text-gray-600 mt-1">
                    Contact: <span className="font-semibold text-gray-900">{activePickup.donorContactPerson}</span>
                  </p>
                </div>
              </div>

              {/* Tap-to-Call Link */}
              <a
                href={`tel:${activePickup.donorPhone}`}
                className="shrink-0 flex items-center gap-1.5 px-3 py-2 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 font-bold text-xs rounded-xl border border-emerald-200 transition-colors shadow-2xs"
                title={`Call ${activePickup.donorName}`}
              >
                <BiPhoneCall size={16} />
                <span className="hidden sm:inline">Call Donor</span>
              </a>
            </div>
          </Card>

          {/* NGO Contact Card */}
          <Card className={`p-4 sm:p-5 border transition-all ${
            isPickedUp ? 'border-blue-300 ring-2 ring-blue-100 bg-white' : 'border-gray-200 bg-gray-50/70'
          }`}>
            <div className="flex items-start justify-between gap-3">
              <div className="flex items-start gap-3">
                <div className="p-2.5 bg-blue-100 text-blue-700 rounded-xl shrink-0">
                  <BiBuildingHouse size={22} />
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200">
                      NGO (Dropoff)
                    </span>
                    {isPickedUp && (
                      <span className="text-[10px] font-bold text-blue-700 bg-blue-50 px-2 py-0.5 rounded">
                        Current Destination
                      </span>
                    )}
                  </div>
                  <h4 className="text-base font-bold text-gray-900 mt-1">{activePickup.ngoName}</h4>
                  <p className="text-xs text-gray-500 mt-0.5">{activePickup.ngoAddress}</p>
                  <p className="text-xs text-gray-600 mt-1">
                    Contact: <span className="font-semibold text-gray-900">{activePickup.ngoContactPerson}</span>
                  </p>
                </div>
              </div>

              {/* Tap-to-Call Link */}
              <a
                href={`tel:${activePickup.ngoPhone}`}
                className="shrink-0 flex items-center gap-1.5 px-3 py-2 bg-blue-50 hover:bg-blue-100 text-blue-700 font-bold text-xs rounded-xl border border-blue-200 transition-colors shadow-2xs"
                title={`Call ${activePickup.ngoName}`}
              >
                <BiPhoneCall size={16} />
                <span className="hidden sm:inline">Call NGO</span>
              </a>
            </div>
          </Card>
        </div>
      </div>

      {/* Stage Action Bar (Sticky or Bottom Action Card) */}
      <div className="sticky bottom-4 z-20">
        <div className="bg-white/95 backdrop-blur-md border border-gray-200 rounded-2xl p-4 sm:p-5 shadow-xl flex flex-col sm:flex-row items-center justify-between gap-4">
          <div>
            <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Delivery Stage Action</p>
            <p className="text-sm font-bold text-gray-900">
              {isAssigned
                ? 'Arrived at Donor location? Confirm food collection.'
                : isPickedUp
                ? 'Arrived at NGO facility? Hand over donation boxes.'
                : 'Delivery completed! Review summary.'}
            </p>
          </div>

          <div className="flex items-center gap-3 w-full sm:w-auto">
            {isAssigned && (
              <button
                type="button"
                disabled={actionLoading}
                onClick={handleStageAction}
                className="w-full sm:w-auto px-6 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-md shadow-emerald-600/25 transition-all flex items-center justify-center gap-2"
              >
                <BiPackage size={20} />
                <span>{actionLoading ? 'Updating Stage...' : 'Confirm Food Pickup'}</span>
              </button>
            )}

            {isPickedUp && (
              <button
                type="button"
                disabled={actionLoading}
                onClick={handleStageAction}
                className="w-full sm:w-auto px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm shadow-md shadow-blue-600/25 transition-all flex items-center justify-center gap-2"
              >
                <BiCheck size={22} />
                <span>{actionLoading ? 'Updating Stage...' : 'Confirm Delivery to NGO'}</span>
              </button>
            )}

            {isDelivered && (
              <button
                type="button"
                onClick={() => setDeliverySuccessModal(true)}
                className="w-full sm:w-auto px-6 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-md transition-all flex items-center justify-center gap-2"
              >
                <BiCheckCircle size={20} />
                <span>View Delivery Summary</span>
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Delivery Success Modal */}
      {(deliverySuccessModal || isDelivered) && (
        <div className="fixed inset-0 z-50 overflow-y-auto">
          <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs transition-opacity animate-in fade-in" />
          
          <div className="flex min-h-full items-center justify-center p-4 text-center sm:p-0">
            <div className="relative transform overflow-hidden rounded-3xl bg-white text-left shadow-2xl transition-all sm:my-8 sm:w-full sm:max-w-md border border-emerald-100 p-6 sm:p-8 animate-in zoom-in-95">
              
              <div className="w-16 h-16 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center mx-auto mb-4 ring-8 ring-emerald-50">
                <BiCheckCircle size={36} />
              </div>

              <div className="text-center">
                <span className="text-xs font-bold uppercase tracking-wider text-emerald-700 bg-emerald-50 px-3 py-1 rounded-full">
                  Mission Accomplished
                </span>
                <h3 className="text-xl sm:text-2xl font-extrabold text-gray-900 mt-2">
                  Delivery Confirmed!
                </h3>
                <p className="text-xs sm:text-sm text-gray-500 mt-1">
                  Food rescue transaction completed and logged into platform records.
                </p>
              </div>

              {/* Delivery Summary Details */}
              <div className="mt-6 bg-gray-50 rounded-2xl p-4 border border-gray-100 space-y-2 text-xs sm:text-sm">
                <div className="flex justify-between py-1 border-b border-gray-200/60">
                  <span className="text-gray-500">Delivered Item</span>
                  <span className="font-bold text-gray-900">{activePickup.foodType}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-gray-200/60">
                  <span className="text-gray-500">Quantity</span>
                  <span className="font-bold text-emerald-700">{activePickup.quantity} {activePickup.unit}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-gray-200/60">
                  <span className="text-gray-500">Delivered To</span>
                  <span className="font-bold text-gray-900">{activePickup.ngoName}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-gray-200/60">
                  <span className="text-gray-500">Donor Source</span>
                  <span className="font-semibold text-gray-700">{activePickup.donorName}</span>
                </div>
                <div className="flex justify-between py-1">
                  <span className="text-gray-500">Route Covered</span>
                  <span className="font-semibold text-gray-900">{activePickup.totalDistance}</span>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="mt-6 flex flex-col gap-2.5">
                <button
                  type="button"
                  onClick={handleFinishDelivery}
                  className="w-full py-3 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-md transition-all flex items-center justify-center gap-2"
                >
                  <span>Complete & Return to Dashboard</span>
                </button>
                <Link
                  to="/volunteer/history"
                  onClick={handleFinishDelivery}
                  className="w-full py-2.5 px-4 text-center rounded-xl border border-gray-200 text-gray-700 hover:bg-gray-50 font-semibold text-xs transition-colors"
                >
                  View Delivery History
                </Link>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ActivePickupPage;
```

---

### `src/pages/volunteer/DeliveryHistoryPage.jsx`

- **Layer / Category:** Volunteer Portal
- **What It Does:** Courier past delivery records with responsive desktop table, mobile card view, summary metrics, and status filter (All, Delivered, Cancelled).
- **Why It Exists & Design Decisions:** Enables volunteers to track their lifetime rescue contributions, distance traveled, and completed missions.

```jsx
import React, { useState, useEffect } from 'react';
import { BiFilterAlt, BiNavigation, BiCheckShield, BiStore, BiBuildingHouse } from 'react-icons/bi';
import Card from '../../components/common/Card';
import { volunteerService } from '../../services/volunteerService';

const DeliveryHistoryPage = () => {
  const [history, setHistory] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [filter, setFilter] = useState('All');

  useEffect(() => {
    const fetchHistory = async () => {
      setIsLoading(true);
      // TODO: Replace with real API call
      const data = await volunteerService.getDeliveryHistory();
      setHistory(data);
      setIsLoading(false);
    };
    fetchHistory();
  }, []);

  const filteredHistory = filter === 'All'
    ? history
    : history.filter((item) => item.status === filter);

  const deliveredCount = history.filter((item) => item.status === 'Delivered').length;
  const cancelledCount = history.filter((item) => item.status === 'Cancelled').length;

  if (isLoading) {
    return (
      <div className="flex justify-center items-center py-24">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-emerald-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-in fade-in duration-300 pb-12">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-gray-900">Delivery History</h1>
          <p className="text-gray-500 text-sm mt-1">
            Complete record of your past food rescue pickups and successful deliveries.
          </p>
        </div>

        {/* Filter Dropdown */}
        <div className="flex items-center gap-2 bg-white border border-gray-300 rounded-xl px-3.5 py-2 shadow-xs self-start sm:self-auto">
          <BiFilterAlt className="text-gray-400" size={18} />
          <label htmlFor="history-status-filter" className="sr-only">Filter past deliveries by status</label>
          <select
            id="history-status-filter"
            className="bg-transparent text-sm font-semibold text-gray-700 focus:outline-none cursor-pointer pr-2"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option value="All">All Statuses ({history.length})</option>
            <option value="Delivered">Delivered ({deliveredCount})</option>
            <option value="Cancelled">Cancelled ({cancelledCount})</option>
          </select>
        </div>
      </div>

      {/* Summary Chips */}
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
        <div className="bg-white rounded-xl p-3 border border-gray-100 shadow-2xs flex items-center gap-3">
          <div className="p-2 rounded-lg bg-emerald-50 text-emerald-700">
            <BiCheckShield size={18} />
          </div>
          <div>
            <p className="text-[11px] text-gray-500 font-medium">Completed Deliveries</p>
            <p className="text-sm font-bold text-gray-900">{deliveredCount}</p>
          </div>
        </div>

        <div className="bg-white rounded-xl p-3 border border-gray-100 shadow-2xs flex items-center gap-3">
          <div className="p-2 rounded-lg bg-blue-50 text-blue-700">
            <BiNavigation size={18} />
          </div>
          <div>
            <p className="text-[11px] text-gray-500 font-medium">Total Logged Tasks</p>
            <p className="text-sm font-bold text-gray-900">{history.length}</p>
          </div>
        </div>

        <div className="bg-white rounded-xl p-3 border border-gray-100 shadow-2xs col-span-2 sm:col-span-1 flex items-center gap-3">
          <div className="p-2 rounded-lg bg-amber-50 text-amber-700">
            <BiStore size={18} />
          </div>
          <div>
            <p className="text-[11px] text-gray-500 font-medium">Filtered Deliveries</p>
            <p className="text-sm font-bold text-gray-900">{filteredHistory.length}</p>
          </div>
        </div>
      </div>

      {/* Desktop Table View */}
      <Card className="overflow-hidden shadow-xs hidden md:block">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50/80">
              <tr>
                <th scope="col" className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">
                  Date & Time
                </th>
                <th scope="col" className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">
                  Donor (Pickup)
                </th>
                <th scope="col" className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">
                  NGO (Dropoff)
                </th>
                <th scope="col" className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">
                  Food Type & Qty
                </th>
                <th scope="col" className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">
                  Distance
                </th>
                <th scope="col" className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">
                  Status
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-100">
              {filteredHistory.length > 0 ? (
                filteredHistory.map((item) => (
                  <tr key={item.id} className="hover:bg-gray-50/80 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap text-xs text-gray-600">
                      <p className="font-semibold text-gray-900">{new Date(item.date).toLocaleDateString()}</p>
                      <p className="text-gray-400">{item.time || item.duration || 'Completed'}</p>
                    </td>

                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      <div className="flex items-center gap-1.5 font-semibold">
                        <BiStore className="text-emerald-600 shrink-0" size={16} />
                        <span>{item.donorName}</span>
                      </div>
                    </td>

                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      <div className="flex items-center gap-1.5 font-semibold">
                        <BiBuildingHouse className="text-blue-600 shrink-0" size={16} />
                        <span>{item.ngoName}</span>
                      </div>
                    </td>

                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                      <p className="font-medium text-gray-900">{item.foodType}</p>
                      <span className="text-xs text-emerald-700 font-semibold bg-emerald-50 px-2 py-0.5 rounded">
                        {item.quantity} {item.unit}
                      </span>
                    </td>

                    <td className="px-6 py-4 whitespace-nowrap text-xs font-semibold text-gray-700">
                      {item.distance}
                    </td>

                    <td className="px-6 py-4 whitespace-nowrap">
                      <span
                        className={`px-3 py-1 inline-flex text-xs leading-5 font-bold rounded-full ${
                          item.status === 'Delivered'
                            ? 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                            : 'bg-red-100 text-red-800 border border-red-200'
                        }`}
                      >
                        {item.status}
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="6" className="px-6 py-12 text-center text-gray-500 text-sm">
                    No past deliveries found matching the "{filter}" status filter.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </Card>

      {/* Mobile-Friendly Cards View (Shown on screens < md) */}
      <div className="space-y-3 md:hidden">
        {filteredHistory.length > 0 ? (
          filteredHistory.map((item) => (
            <Card key={item.id} className="p-4 shadow-2xs border border-gray-100">
              <div className="flex items-start justify-between gap-2 pb-2.5 border-b border-gray-100">
                <div>
                  <p className="text-xs text-gray-500 font-medium">
                    {new Date(item.date).toLocaleDateString()} {item.time && `• ${item.time}`}
                  </p>
                  <h4 className="text-sm font-bold text-gray-900 mt-0.5">{item.foodType}</h4>
                </div>
                <span
                  className={`px-2.5 py-0.5 text-xs font-bold rounded-full shrink-0 ${
                    item.status === 'Delivered'
                      ? 'bg-emerald-100 text-emerald-800'
                      : 'bg-red-100 text-red-800'
                  }`}
                >
                  {item.status}
                </span>
              </div>

              <div className="mt-3 space-y-1.5 text-xs">
                <div className="flex items-center justify-between text-gray-600">
                  <span className="flex items-center gap-1">
                    <BiStore className="text-emerald-600" size={14} />
                    <span>From: <strong>{item.donorName}</strong></span>
                  </span>
                  <span className="font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">
                    {item.quantity} {item.unit}
                  </span>
                </div>

                <div className="flex items-center justify-between text-gray-600">
                  <span className="flex items-center gap-1">
                    <BiBuildingHouse className="text-blue-600" size={14} />
                    <span>To: <strong>{item.ngoName}</strong></span>
                  </span>
                  <span className="text-gray-500">{item.distance}</span>
                </div>
              </div>
            </Card>
          ))
        ) : (
          <Card className="p-8 text-center text-gray-500 text-sm">
            No past deliveries found matching the "{filter}" status filter.
          </Card>
        )}
      </div>
    </div>
  );
};

export default DeliveryHistoryPage;
```

---

## 4.9 Custom React Hooks

### `src/hooks/useDonations.js`

- **Layer / Category:** Custom React Hooks
- **What It Does:** Custom React hook encapsulating donation fetching, loading states, and error handling for donor components.
- **Why It Exists & Design Decisions:** Separates data fetching logic from presentation components, making code reusable and easier to test.

```javascript
import { useState, useEffect } from 'react';
import { donorService } from '../services/donorService';

export const useDonations = () => {
  const [donations, setDonations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchDonations = async () => {
      try {
        setLoading(true);
        const data = await donorService.getAllDonations();
        setDonations(data);
      } catch (err) {
        setError('Failed to fetch donations');
      } finally {
        setLoading(false);
      }
    };

    fetchDonations();
  }, []);

  return { donations, loading, error };
};
```

---

### `src/hooks/useMatchedDonations.js`

- **Layer / Category:** Custom React Hooks
- **What It Does:** Custom React hook fetching NGO matches, sorting items by urgencyScore descending, and providing a refetch callback.
- **Why It Exists & Design Decisions:** Centralizes algorithmic sorting and reactive refresh logic when matches are accepted or rejected.

```javascript
import { useState, useEffect, useCallback } from 'react';
import { ngoService } from '../services/ngoService';

export const useMatchedDonations = () => {
  const [donations, setDonations] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchDonations = useCallback(async () => {
    setIsLoading(true);
    try {
      const data = await ngoService.getMatchedDonations();
      // Sort by urgency score descending
      const sortedData = [...data].sort((a, b) => b.urgencyScore - a.urgencyScore);
      setDonations(sortedData);
      setError(null);
    } catch (err) {
      setError(err.message || 'Failed to fetch matched donations');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDonations();
  }, [fetchDonations]);

  return { donations, setDonations, isLoading, error, refetch: fetchDonations };
};
```

---

### `src/hooks/useVolunteerPickups.js`

- **Layer / Category:** Custom React Hooks
- **What It Does:** Custom React hook managing full volunteer state: profile, online availability, impact metrics, active pickup, simulated dispatch, and stage transitions.
- **Why It Exists & Design Decisions:** Single source of truth for volunteer state across dashboard, active mission, and history views.

```javascript
import { useState, useEffect, useCallback } from 'react';
import { volunteerService } from '../services/volunteerService';

export const useVolunteerPickups = () => {
  const [profile, setProfile] = useState(null);
  const [isAvailable, setIsAvailable] = useState(true);
  const [stats, setStats] = useState({
    deliveriesCompleted: 0,
    distanceCoveredKm: 0,
    activePickups: 0
  });
  const [activePickup, setActivePickup] = useState(null);
  const [incomingAssignment, setIncomingAssignment] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchData = useCallback(async () => {
    setIsLoading(true);
    try {
      const [profileData, statsData, activeData] = await Promise.all([
        volunteerService.getVolunteerProfile(),
        volunteerService.getStats(),
        volunteerService.getActivePickup()
      ]);

      setProfile(profileData);
      setIsAvailable(profileData.isAvailable);
      setStats(statsData);
      setActivePickup(activeData);
      setError(null);
    } catch (err) {
      setError(err.message || 'Failed to load volunteer details');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const toggleAvailability = async () => {
    const nextState = !isAvailable;
    setIsAvailable(nextState);
    await volunteerService.setAvailability(nextState);
  };

  const simulateNewAssignment = () => {
    if (!isAvailable) {
      return { success: false, reason: 'Volunteer is unavailable' };
    }
    const assignment = volunteerService.simulateIncomingAssignment();
    setIncomingAssignment(assignment);
    return { success: true, assignment };
  };

  const acceptAssignment = async (assignment) => {
    setActionLoading(true);
    try {
      const target = assignment || incomingAssignment;
      if (!target) return;
      const res = await volunteerService.acceptPickup(target);
      if (res.success) {
        setActivePickup(res.pickup);
        setIncomingAssignment(null);
        const updatedStats = await volunteerService.getStats();
        setStats(updatedStats);
      }
    } finally {
      setActionLoading(false);
    }
  };

  const declineAssignment = async (assignmentId) => {
    const id = assignmentId || incomingAssignment?.id;
    if (id) {
      await volunteerService.declinePickup(id);
    }
    setIncomingAssignment(null);
  };

  const confirmPickup = async () => {
    if (!activePickup) return;
    setActionLoading(true);
    try {
      const res = await volunteerService.updatePickupStage(activePickup.id, 'PICKED_UP');
      if (res.success) {
        setActivePickup(res.pickup);
      }
    } finally {
      setActionLoading(false);
    }
  };

  const confirmDelivery = async () => {
    if (!activePickup) return;
    setActionLoading(true);
    try {
      const res = await volunteerService.updatePickupStage(activePickup.id, 'DELIVERED');
      if (res.success) {
        setActivePickup(res.pickup);
        const updatedStats = await volunteerService.getStats();
        setStats(updatedStats);
      }
    } finally {
      setActionLoading(false);
    }
  };

  const dismissCompletedDelivery = async () => {
    setActionLoading(true);
    try {
      await volunteerService.clearActivePickup();
      setActivePickup(null);
      const updatedStats = await volunteerService.getStats();
      setStats(updatedStats);
    } finally {
      setActionLoading(false);
    }
  };

  return {
    profile,
    isAvailable,
    stats,
    activePickup,
    incomingAssignment,
    isLoading,
    actionLoading,
    error,
    toggleAvailability,
    simulateNewAssignment,
    acceptAssignment,
    declineAssignment,
    confirmPickup,
    confirmDelivery,
    dismissCompletedDelivery,
    refetch: fetchData
  };
};
```

---

## 4.10 Services & State Simulation Engine

### `src/services/mockData.js`

- **Layer / Category:** Services & State Simulation Engine
- **What It Does:** Mock dataset defining MOCK_DONOR profile and initial MOCK_DONATIONS with realistic food rescue photos and timestamps.
- **Why It Exists & Design Decisions:** Enables rapid prototype development and realistic UI testing prior to backend API readiness.

```javascript
import { DONATION_STATUS } from '../utils/constants';

// TODO: Replace with real API call later
export const MOCK_DONOR = {
  id: 'd1',
  name: 'Green Harvest Bakery',
  email: 'hello@greenharvest.com'
};

export const MOCK_DONATIONS = [
  {
    id: '1',
    foodType: 'Assorted Bread and Pastries',
    quantity: 15,
    unit: 'kg',
    status: DONATION_STATUS.POSTED,
    postedAt: '2026-10-04T08:30:00Z',
    expiryTime: '2026-10-05T08:30:00Z',
    matchedNgo: null,
    imageUrl: 'https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&q=80&w=400&h=300',
    aiFreshness: 'High'
  },
  {
    id: '2',
    foodType: 'Cooked Rice and Curry',
    quantity: 50,
    unit: 'plates',
    status: DONATION_STATUS.MATCHED,
    postedAt: '2026-10-03T18:00:00Z',
    expiryTime: '2026-10-04T12:00:00Z',
    matchedNgo: 'Hope Foundation',
    imageUrl: 'https://images.unsplash.com/photo-1512152272829-e3139592d56f?auto=format&fit=crop&q=80&w=400&h=300',
    aiFreshness: 'Medium'
  },
  {
    id: '3',
    foodType: 'Fresh Vegetables',
    quantity: 20,
    unit: 'kg',
    status: DONATION_STATUS.DELIVERED,
    postedAt: '2026-10-01T09:00:00Z',
    expiryTime: '2026-10-05T09:00:00Z',
    matchedNgo: 'City Food Bank',
    imageUrl: 'https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&q=80&w=400&h=300',
    aiFreshness: 'High'
  },
  {
    id: '4',
    foodType: 'Canned Soup',
    quantity: 100,
    unit: 'liters',
    status: DONATION_STATUS.PICKED_UP,
    postedAt: '2026-10-02T10:00:00Z',
    expiryTime: '2027-10-02T10:00:00Z',
    matchedNgo: 'Shelter Aid',
    imageUrl: 'https://images.unsplash.com/photo-1584269600464-37b1b58a9fe7?auto=format&fit=crop&q=80&w=400&h=300',
    aiFreshness: 'High'
  }
];
```

---

### `src/services/donorService.js`

- **Layer / Category:** Services & State Simulation Engine
- **What It Does:** Service module simulating asynchronous backend API calls for donor dashboard stats, donation listings, and AI freshness checks with automatic NGO matching.
- **Why It Exists & Design Decisions:** Decouples UI components from backend communication layer and coordinates cross-portal data synchronization.

```javascript
import { MOCK_DONATIONS, MOCK_DONOR } from './mockData';
import { ngoService } from './ngoService';

// TODO: Replace with actual Axios calls
export const donorService = {
  getDashboardStats: async () => {
    return new Promise((resolve) => {
      setTimeout(() => {
        const total = MOCK_DONATIONS.length;
        const pending = MOCK_DONATIONS.filter(d => d.status === 'Posted').length;
        const delivered = MOCK_DONATIONS.filter(d => d.status === 'Delivered').length;
        
        resolve({
          donorName: MOCK_DONOR.name,
          stats: { total, pending, delivered },
          recentDonations: MOCK_DONATIONS.slice(0, 3)
        });
      }, 300);
    });
  },

  getAllDonations: async () => {
    return new Promise((resolve) => {
      setTimeout(() => resolve([...MOCK_DONATIONS]), 300);
    });
  },

  postDonation: async (donationData) => {
    return new Promise((resolve) => {
      setTimeout(() => {
        // Simulate AI Freshness check
        const aiFreshness = 'Fresh — High Priority';
        const newId = Date.now().toString();

        let imageUrl = 'https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&q=80&w=400&h=300';
        if (donationData.image && typeof donationData.image === 'object') {
          try {
            imageUrl = URL.createObjectURL(donationData.image);
          } catch {
            // fallback
          }
        }

        const newDonation = {
          id: newId,
          foodType: donationData.foodType,
          quantity: Number(donationData.quantity) || 1,
          unit: donationData.unit || 'kg',
          status: 'Posted',
          postedAt: new Date().toISOString(),
          expiryTime: donationData.expiryTime || new Date(Date.now() + 24 * 60 * 60 * 1000).toISOString(),
          matchedNgo: 'Hope Foundation',
          imageUrl,
          aiFreshness
        };

        // Add to active donor donations
        MOCK_DONATIONS.unshift(newDonation);

        // Add to matched donations in NGO module
        ngoService.addMatchedDonation({
          id: 'm_' + newId,
          donationId: newId,
          donorName: MOCK_DONOR.name,
          foodType: newDonation.foodType,
          quantity: newDonation.quantity,
          unit: newDonation.unit,
          distance: '1.2 km',
          urgency: 'High',
          urgencyScore: 92,
          aiFreshness: 'High',
          expiryTime: newDonation.expiryTime,
          imageUrl: newDonation.imageUrl
        });

        resolve({ success: true, donation: newDonation, aiResult: aiFreshness });
      }, 1000);
    });
  }
};
```

---

### `src/services/ngoService.js`

- **Layer / Category:** Services & State Simulation Engine
- **What It Does:** Service module managing NGO profile, matched donation pool, delivery history, and accept/reject state transitions that update donor records.
- **Why It Exists & Design Decisions:** Simulates the matching backend engine that transfers claimed food from pending to accepted and creates history logs.

```javascript
import { MOCK_DONATIONS } from './mockData';

// TODO: Replace with real API calls later
export const MOCK_NGO = {
  id: 'ngo1',
  name: 'Hope Foundation'
};

export const MOCK_MATCHED_DONATIONS = [
  {
    id: 'm1',
    donorName: 'Green Harvest Bakery',
    foodType: 'Assorted Bread and Pastries',
    quantity: 15,
    unit: 'kg',
    distance: '2.5 km',
    urgency: 'High',
    urgencyScore: 95,
    aiFreshness: 'High',
    expiryTime: new Date(Date.now() + 4 * 60 * 60 * 1000).toISOString(), // 4 hours from now
    imageUrl: 'https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&q=80&w=400&h=300'
  },
  {
    id: 'm2',
    donorName: 'City Catering',
    foodType: 'Cooked Rice and Curry',
    quantity: 50,
    unit: 'plates',
    distance: '5.1 km',
    urgency: 'Medium',
    urgencyScore: 65,
    aiFreshness: 'Medium',
    expiryTime: new Date(Date.now() + 12 * 60 * 60 * 1000).toISOString(), // 12 hours from now
    imageUrl: 'https://images.unsplash.com/photo-1512152272829-e3139592d56f?auto=format&fit=crop&q=80&w=400&h=300'
  },
  {
    id: 'm3',
    donorName: 'Fresh Mart',
    foodType: 'Fresh Vegetables',
    quantity: 20,
    unit: 'kg',
    distance: '1.2 km',
    urgency: 'Low',
    urgencyScore: 30,
    aiFreshness: 'High',
    expiryTime: new Date(Date.now() + 48 * 60 * 60 * 1000).toISOString(), // 48 hours from now
    imageUrl: 'https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&q=80&w=400&h=300'
  },
  {
    id: 'm4',
    donorName: 'Downtown Deli',
    foodType: 'Sandwiches',
    quantity: 25,
    unit: 'plates',
    distance: '3.0 km',
    urgency: 'High',
    urgencyScore: 85,
    aiFreshness: 'High',
    expiryTime: new Date(Date.now() + 2 * 60 * 60 * 1000).toISOString(), // 2 hours from now
    imageUrl: 'https://images.unsplash.com/photo-1481070555726-e2fe8357725c?auto=format&fit=crop&q=80&w=400&h=300'
  },
  {
    id: 'm5',
    donorName: 'Super Fresh Market',
    foodType: 'Dairy and Eggs',
    quantity: 10,
    unit: 'kg',
    distance: '8.4 km',
    urgency: 'Medium',
    urgencyScore: 55,
    aiFreshness: 'High',
    expiryTime: new Date(Date.now() + 24 * 60 * 60 * 1000).toISOString(), // 24 hours from now
    imageUrl: 'https://images.unsplash.com/photo-1550583724-b2692b85b150?auto=format&fit=crop&q=80&w=400&h=300'
  }
];

export const MOCK_NGO_HISTORY = [
  {
    id: 'h1',
    date: '2026-10-01',
    donorName: 'Downtown Deli',
    foodType: 'Sandwiches',
    quantity: 30,
    unit: 'plates',
    status: 'Delivered'
  },
  {
    id: 'h2',
    date: '2026-10-02',
    donorName: 'Fresh Mart',
    foodType: 'Fruit Boxes',
    quantity: 10,
    unit: 'kg',
    status: 'Delivered'
  },
  {
    id: 'h3',
    date: '2026-10-03',
    donorName: 'City Catering',
    foodType: 'Pasta',
    quantity: 40,
    unit: 'plates',
    status: 'Cancelled'
  }
];

export const ngoService = {
  getNgoProfile: async () => {
    return new Promise(resolve => setTimeout(() => resolve(MOCK_NGO), 300));
  },
  getMatchedDonations: async () => {
    return new Promise(resolve => setTimeout(() => resolve(MOCK_MATCHED_DONATIONS), 300));
  },
  getDonationHistory: async () => {
    return new Promise(resolve => setTimeout(() => resolve(MOCK_NGO_HISTORY), 300));
  },
  addMatchedDonation: (item) => {
    MOCK_MATCHED_DONATIONS.unshift(item);
  },
  acceptMatch: async (matchId) => {
    return new Promise((resolve) => {
      setTimeout(() => {
        const index = MOCK_MATCHED_DONATIONS.findIndex(m => m.id === matchId);
        if (index !== -1) {
          const match = MOCK_MATCHED_DONATIONS[index];
          MOCK_MATCHED_DONATIONS.splice(index, 1);
          MOCK_NGO_HISTORY.unshift({
            id: 'h_' + Date.now(),
            date: new Date().toISOString().split('T')[0],
            donorName: match.donorName,
            foodType: match.foodType,
            quantity: match.quantity,
            unit: match.unit,
            status: 'Delivered'
          });
          // Update donation status in donor's list as well
          const donorItem = MOCK_DONATIONS.find(d => d.id === match.donationId || d.foodType === match.foodType);
          if (donorItem) {
            donorItem.status = 'Matched';
            donorItem.matchedNgo = MOCK_NGO.name;
          }
        }
        resolve({ success: true });
      }, 500);
    });
  },
  rejectMatch: async (matchId) => {
    return new Promise((resolve) => {
      setTimeout(() => {
        const index = MOCK_MATCHED_DONATIONS.findIndex(m => m.id === matchId);
        if (index !== -1) {
          MOCK_MATCHED_DONATIONS.splice(index, 1);
        }
        resolve({ success: true });
      }, 500);
    });
  }
};
```

---

### `src/services/volunteerService.js`

- **Layer / Category:** Services & State Simulation Engine
- **What It Does:** Comprehensive courier dispatch service handling volunteer profile, stats, availability, simulated nearest-neighbor assignments, and stage updates.
- **Why It Exists & Design Decisions:** Implements the automated nearest-neighbor dispatch simulation and state persistence for active missions.

```javascript
// TODO: Replace with real API calls later
// Mock volunteer service for nearest-neighbor pickup and delivery workflow

export const MOCK_VOLUNTEER = {
  id: 'vol_101',
  name: 'Arun Kumar',
  phone: '+91 98765 43210',
  vehicle: 'Motorcycle (TN-09-CB-4321)',
  rating: 4.92,
  deliveriesCount: 28,
  isAvailable: true,
  currentLocation: 'T. Nagar, Chennai'
};

export const MOCK_VOLUNTEER_STATS = {
  deliveriesCompleted: 28,
  distanceCoveredKm: 142.5,
  activePickups: 1,
  mealsRescued: 420
};

export let activePickupState = {
  id: 'PK-8921',
  donorName: 'Green Harvest Bakery',
  donorAddress: '124 Market Road, T. Nagar, Chennai',
  donorPhone: '+91 98765 11223',
  donorContactPerson: 'Chef Ramesh',
  ngoName: 'Anbu Illam Orphanage',
  ngoAddress: '45 Cross Street, Anna Nagar, Chennai',
  ngoPhone: '+91 98765 99887',
  ngoContactPerson: 'Sister Mary',
  foodType: 'Fresh Bread & Pastries',
  quantity: 15,
  unit: 'kg',
  urgency: 'High',
  urgencyScore: 92,
  stage: 'ASSIGNED', // 'ASSIGNED' -> 'PICKED_UP' -> 'DELIVERED'
  volunteerDistanceToDonor: '1.8 km',
  donorToNgoDistance: '3.4 km',
  totalDistance: '5.2 km',
  estimatedTime: '22 mins',
  routeSteps: [
    {
      step: 1,
      title: 'Head to Donor Pickup',
      location: 'Green Harvest Bakery',
      address: '124 Market Road, T. Nagar',
      distance: '1.8 km',
      eta: '8 mins',
      instruction: 'Collect 15 kg freshly baked bread & pastries from the kitchen dispatch counter.'
    },
    {
      step: 2,
      title: 'Deliver to NGO',
      location: 'Anbu Illam Orphanage',
      address: '45 Cross Street, Anna Nagar',
      distance: '3.4 km',
      eta: '14 mins',
      instruction: 'Hand over donation boxes to Sister Mary at the community food pantry.'
    }
  ],
  notes: 'Fragile bakery items. Keep containers upright in delivery box.',
  assignedAt: new Date(Date.now() - 15 * 60 * 1000).toISOString()
};

export const SIMULATED_ASSIGNMENTS = [
  {
    id: 'PK-9042',
    donorName: 'Annapoorna Caterers',
    donorAddress: '78 Cathedral Road, Gopalapuram, Chennai',
    donorPhone: '+91 98401 23456',
    donorContactPerson: 'Venkatesh S.',
    ngoName: 'Hope Foundation Home',
    ngoAddress: '12 Beach Road, Santhome, Chennai',
    ngoPhone: '+91 98402 34567',
    ngoContactPerson: 'Kavitha R.',
    foodType: 'Hot Cooked Meals (Rice & Sambhar)',
    quantity: 40,
    unit: 'plates',
    urgency: 'High',
    urgencyScore: 96,
    stage: 'ASSIGNED',
    volunteerDistanceToDonor: '1.4 km',
    donorToNgoDistance: '4.2 km',
    totalDistance: '5.6 km',
    estimatedTime: '24 mins',
    routeSteps: [
      {
        step: 1,
        title: 'Head to Donor Pickup',
        location: 'Annapoorna Caterers',
        address: '78 Cathedral Road, Gopalapuram',
        distance: '1.4 km',
        eta: '6 mins',
        instruction: 'Collect 4 insulated meal containers from banquet back-gate.'
      },
      {
        step: 2,
        title: 'Deliver to NGO',
        location: 'Hope Foundation Home',
        address: '12 Beach Road, Santhome',
        distance: '4.2 km',
        eta: '18 mins',
        instruction: 'Deliver to kitchen reception and obtain digital acknowledgement.'
      }
    ],
    notes: 'Hot food packed in thermal containers. Complete delivery within 2 hours.',
    assignedAt: new Date().toISOString()
  },
  {
    id: 'PK-9108',
    donorName: 'City Greens Supermarket',
    donorAddress: '55 1st Main Rd, Kilpauk, Chennai',
    donorPhone: '+91 94441 55667',
    donorContactPerson: 'Muthu Kumar',
    ngoName: 'Karuna Children Trust',
    ngoAddress: '88 EVR Lane, Egmore, Chennai',
    ngoPhone: '+91 94442 88990',
    ngoContactPerson: 'David Sundaram',
    foodType: 'Fresh Apples, Oranges & Melons',
    quantity: 25,
    unit: 'kg',
    urgency: 'Medium',
    urgencyScore: 70,
    stage: 'ASSIGNED',
    volunteerDistanceToDonor: '2.3 km',
    donorToNgoDistance: '2.8 km',
    totalDistance: '5.1 km',
    estimatedTime: '19 mins',
    routeSteps: [
      {
        step: 1,
        title: 'Head to Donor Pickup',
        location: 'City Greens Supermarket',
        address: '55 1st Main Rd, Kilpauk',
        distance: '2.3 km',
        eta: '9 mins',
        instruction: 'Pick up 3 marked food rescue crates near loading dock.'
      },
      {
        step: 2,
        title: 'Deliver to NGO',
        location: 'Karuna Children Trust',
        address: '88 EVR Lane, Egmore',
        distance: '2.8 km',
        eta: '10 mins',
        instruction: 'Transfer fruit crates to dining hall staff.'
      }
    ],
    notes: 'Handle with care. Fruit boxes are pre-weighed and sealed.',
    assignedAt: new Date().toISOString()
  }
];

export const MOCK_DELIVERY_HISTORY = [
  {
    id: 'DEL-1049',
    date: '2026-10-19',
    time: '16:45',
    donorName: 'Green Harvest Bakery',
    ngoName: 'Anbu Illam Orphanage',
    foodType: 'Assorted Bread & Buns',
    quantity: 12,
    unit: 'kg',
    distance: '4.8 km',
    duration: '20 mins',
    status: 'Delivered',
    notes: 'Successfully delivered to Sister Mary'
  },
  {
    id: 'DEL-1048',
    date: '2026-10-18',
    time: '14:20',
    donorName: 'City Feast Banquet Hall',
    ngoName: 'Asha Nivas Care Home',
    foodType: 'Buffet Rice & Sambar',
    quantity: 65,
    unit: 'plates',
    distance: '7.2 km',
    duration: '32 mins',
    status: 'Delivered',
    notes: 'Served 65 residents lunch'
  },
  {
    id: 'DEL-1047',
    date: '2026-10-17',
    time: '21:10',
    donorName: 'Spice Junction Bistro',
    ngoName: 'Grace Children Shelter',
    foodType: 'Veg Biryani & Gravy',
    quantity: 35,
    unit: 'plates',
    distance: '5.5 km',
    duration: '22 mins',
    status: 'Delivered',
    notes: 'Packed dinner meals received'
  },
  {
    id: 'DEL-1046',
    date: '2026-10-15',
    time: '11:30',
    donorName: 'Metro Daily Mart',
    ngoName: 'Anbu Illam Orphanage',
    foodType: 'Fresh Apples & Bananas',
    quantity: 25,
    unit: 'kg',
    distance: '3.1 km',
    duration: '15 mins',
    status: 'Delivered',
    notes: 'Good quality fresh fruits'
  },
  {
    id: 'DEL-1045',
    date: '2026-10-14',
    time: '19:00',
    donorName: 'Golden Leaf Banquet',
    ngoName: 'Karuna Bhavan',
    foodType: 'Steamed Rice & Dal',
    quantity: 50,
    unit: 'plates',
    distance: '8.4 km',
    duration: '35 mins',
    status: 'Cancelled',
    notes: 'Donor kitchen reported food spoiled before pickup'
  },
  {
    id: 'DEL-1044',
    date: '2026-10-12',
    time: '17:15',
    donorName: 'Daily Bake Hub',
    ngoName: 'Hope Foundation Home',
    foodType: 'Whole Wheat Bread & Rolls',
    quantity: 20,
    unit: 'packs',
    distance: '3.9 km',
    duration: '18 mins',
    status: 'Delivered',
    notes: 'Received by storage staff'
  }
];

let simulatedIndex = 0;

export const volunteerService = {
  // TODO: Replace with real API call
  getVolunteerProfile: async () => {
    return new Promise((resolve) => {
      setTimeout(() => resolve({ ...MOCK_VOLUNTEER }), 250);
    });
  },

  // TODO: Replace with real API call
  getStats: async () => {
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          ...MOCK_VOLUNTEER_STATS,
          activePickups: activePickupState ? 1 : 0
        });
      }, 250);
    });
  },

  // TODO: Replace with real API call
  setAvailability: async (isAvailable) => {
    return new Promise((resolve) => {
      setTimeout(() => {
        MOCK_VOLUNTEER.isAvailable = isAvailable;
        resolve({ success: true, isAvailable });
      }, 200);
    });
  },

  // TODO: Replace with real API call
  getActivePickup: async () => {
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve(activePickupState ? { ...activePickupState } : null);
      }, 250);
    });
  },

  // TODO: Replace with real API call
  acceptPickup: async (pickupData) => {
    return new Promise((resolve) => {
      setTimeout(() => {
        activePickupState = {
          ...pickupData,
          stage: 'ASSIGNED'
        };
        MOCK_VOLUNTEER_STATS.activePickups = 1;
        resolve({ success: true, pickup: activePickupState });
      }, 300);
    });
  },

  // TODO: Replace with real API call
  declinePickup: async (pickupId) => {
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({ success: true, declinedId: pickupId });
      }, 200);
    });
  },

  // TODO: Replace with real API call
  updatePickupStage: async (pickupId, nextStage) => {
    return new Promise((resolve) => {
      setTimeout(() => {
        if (!activePickupState || activePickupState.id !== pickupId) {
          resolve({ success: false, error: 'Pickup not found' });
          return;
        }

        activePickupState.stage = nextStage;

        if (nextStage === 'DELIVERED') {
          // Add to delivery history
          const completedItem = {
            id: `DEL-${Date.now().toString().slice(-4)}`,
            date: new Date().toISOString().split('T')[0],
            time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            donorName: activePickupState.donorName,
            ngoName: activePickupState.ngoName,
            foodType: activePickupState.foodType,
            quantity: activePickupState.quantity,
            unit: activePickupState.unit,
            distance: activePickupState.totalDistance,
            duration: activePickupState.estimatedTime,
            status: 'Delivered',
            notes: `Successfully rescued and delivered to ${activePickupState.ngoName}`
          };

          MOCK_DELIVERY_HISTORY.unshift(completedItem);
          MOCK_VOLUNTEER_STATS.deliveriesCompleted += 1;
          const distNum = parseFloat(activePickupState.totalDistance) || 5;
          MOCK_VOLUNTEER_STATS.distanceCoveredKm = parseFloat((MOCK_VOLUNTEER_STATS.distanceCoveredKm + distNum).toFixed(1));
        }

        resolve({ success: true, pickup: { ...activePickupState } });
      }, 350);
    });
  },

  // Clear active pickup after completed delivery review
  clearActivePickup: async () => {
    return new Promise((resolve) => {
      setTimeout(() => {
        activePickupState = null;
        MOCK_VOLUNTEER_STATS.activePickups = 0;
        resolve({ success: true });
      }, 200);
    });
  },

  // TODO: Replace with real API call
  getDeliveryHistory: async () => {
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve([...MOCK_DELIVERY_HISTORY]);
      }, 250);
    });
  },

  // Simulate arrival of an automated nearest-neighbor assignment
  simulateIncomingAssignment: () => {
    const template = SIMULATED_ASSIGNMENTS[simulatedIndex % SIMULATED_ASSIGNMENTS.length];
    simulatedIndex += 1;
    return {
      ...template,
      id: `PK-${Math.floor(1000 + Math.random() * 9000)}`,
      assignedAt: new Date().toISOString()
    };
  }
};
```

---

## 4.11 Utilities & Constants

### `src/utils/constants.js`

- **Layer / Category:** Utilities & Constants
- **What It Does:** Platform-wide constants including DONATION_STATUS enum (POSTED, MATCHED, PICKED_UP, DELIVERED).
- **Why It Exists & Design Decisions:** Eliminates magic strings and ensures consistent state identifiers across all services and components.

```javascript
export const DONATION_STATUS = {
  POSTED: 'Posted',
  MATCHED: 'Matched',
  PICKED_UP: 'Picked Up',
  DELIVERED: 'Delivered'
};
```

---

### `src/utils/formatters.js`

- **Layer / Category:** Utilities & Constants
- **What It Does:** Utility functions for human-readable date formatting (formatDate) and status badge color mapping (getStatusColor).
- **Why It Exists & Design Decisions:** Prevents redundant date parsing logic and standardizes Tailwind color themes for donation lifecycle states.

```javascript
export const formatDate = (dateString) => {
  if (!dateString) return '';
  const options = { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
  return new Date(dateString).toLocaleDateString('en-US', options);
};

export const getStatusColor = (status) => {
  switch (status) {
    case 'Posted': return 'bg-blue-100 text-blue-800 border-blue-200';
    case 'Matched': return 'bg-purple-100 text-purple-800 border-purple-200';
    case 'Picked Up': return 'bg-amber-100 text-amber-800 border-amber-200';
    case 'Delivered': return 'bg-primary-100 text-primary-800 border-primary-200';
    default: return 'bg-gray-100 text-gray-800 border-gray-200';
  }
};
```

---

## 5. Evaluation Guide for ChatGPT Code Review

When pasting this document into ChatGPT for an architectural and code quality review, consider using the following structured prompt:

```markdown
You are a Principal Software Architect and Security Auditor reviewing the ResQ Smart Food Rescue Platform.
Review the architecture and source code provided above against the following dimensions:

1. **Architectural Cohesion & Separation of Concerns:**
   - Assess the division across Donor, NGO, and Volunteer domains.
   - Evaluate whether the service layer is decoupled enough to swap mock data for real REST/GraphQL APIs (Axios/React Query/TanStack).
2. **State Management & React Best Practices:**
   - Analyze state lifting, custom hooks (`useVolunteerPickups`, `useMatchedDonations`), and re-render optimization.
   - Are there any state synchronization risks between the cross-portal simulation stores?
3. **User Experience & Responsive Design:**
   - Evaluate accessibility (ARIA labels, keyboard navigation, high-contrast statuses).
   - Review mobile responsiveness (drawer menus, swipeable tables vs card views).
4. **Security & Production Readiness:**
   - Identify vulnerabilities (e.g., `URL.createObjectURL` lifecycle cleanup, phone number sanitation, input validation).
   - Suggest production improvements for real-time WebSocket/SSE notifications, GPS tracking, and offline persistence.
5. **Concrete Refactoring Recommendations:**
   - Provide prioritized suggestions (High / Medium / Low) with before/after code snippets.
```
