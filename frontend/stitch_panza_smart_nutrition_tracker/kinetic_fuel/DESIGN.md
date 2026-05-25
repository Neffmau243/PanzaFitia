---
name: Kinetic Fuel
colors:
  surface: '#f8fafb'
  surface-dim: '#d8dadb'
  surface-bright: '#f8fafb'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f2f4f5'
  surface-container: '#eceeef'
  surface-container-high: '#e6e8e9'
  surface-container-highest: '#e1e3e4'
  on-surface: '#191c1d'
  on-surface-variant: '#45474c'
  inverse-surface: '#2e3132'
  inverse-on-surface: '#eff1f2'
  outline: '#76777d'
  outline-variant: '#c6c6cc'
  surface-tint: '#575e70'
  primary: '#040a18'
  on-primary: '#ffffff'
  primary-container: '#1a2130'
  on-primary-container: '#81889b'
  inverse-primary: '#c0c6da'
  secondary: '#a63b00'
  on-secondary: '#ffffff'
  secondary-container: '#fe5f00'
  on-secondary-container: '#521900'
  tertiary: '#180600'
  on-tertiary: '#ffffff'
  tertiary-container: '#3b1700'
  on-tertiary-container: '#db6800'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#dce2f7'
  primary-fixed-dim: '#c0c6da'
  on-primary-fixed: '#141b2a'
  on-primary-fixed-variant: '#404757'
  secondary-fixed: '#ffdbce'
  secondary-fixed-dim: '#ffb599'
  on-secondary-fixed: '#370e00'
  on-secondary-fixed-variant: '#7f2b00'
  tertiary-fixed: '#ffdbc8'
  tertiary-fixed-dim: '#ffb68b'
  on-tertiary-fixed: '#321200'
  on-tertiary-fixed-variant: '#753400'
  background: '#f8fafb'
  on-background: '#191c1d'
  surface-variant: '#e1e3e4'
typography:
  display:
    fontFamily: Outfit
    fontSize: 48px
    fontWeight: '700'
    lineHeight: 56px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Outfit
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
    letterSpacing: -0.01em
  headline-lg-mobile:
    fontFamily: Outfit
    fontSize: 28px
    fontWeight: '700'
    lineHeight: 36px
  headline-md:
    fontFamily: Outfit
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  body-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 18px
    fontWeight: '400'
    lineHeight: 28px
  body-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-sm:
    fontFamily: Plus Jakarta Sans
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 14px
    fontWeight: '600'
    lineHeight: 20px
    letterSpacing: 0.02em
  label-sm:
    fontFamily: Plus Jakarta Sans
    fontSize: 12px
    fontWeight: '700'
    lineHeight: 16px
    letterSpacing: 0.05em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  base: 8px
  xs: 4px
  sm: 12px
  md: 24px
  lg: 40px
  xl: 64px
  gutter: 24px
  margin-mobile: 16px
  margin-desktop: 48px
---

## Brand & Style

The design system is built on the philosophy of **"Precision meets Energy."** It targets health-conscious individuals who view nutrition through a lens of performance and data, yet crave a brand that feels alive and motivating rather than clinical. 

The aesthetic is **Corporate Modern with a High-Contrast edge**. It utilizes a clean, systematic layout inspired by high-end tech platforms, punctuated by aggressive, vibrant pops of color that stimulate appetite and action. The interface should feel structured and reliable, conveying authority in nutritional science, while the energetic palette and geometric forms keep the experience feeling fast-paced and optimistic.

## Colors

The palette is anchored by **Deep Midnight Blue (#1A2130)**, used for primary surfaces, navigation, and core brand elements to establish a tech-forward foundation. 

**Electric Orange (#FF5F00)** serves as the high-energy "pulse" of the UI, reserved for primary calls-to-action and critical data visualizations. **Coral (#FF8225)** acts as a secondary accent to add warmth and depth to gradients or secondary status indicators. 

The canvas is a **Very Light Cool Grey (#F5F7F8)**, which provides more sophisticated contrast than pure white. For health-positive indicators, **Teal (#00A97F)** is used to signal vitality and "green-light" status without falling into generic fitness clichés.

## Typography

This design system utilizes a dual-typeface strategy to balance impact with readability. 

**Outfit** is the display face, chosen for its geometric precision and modern weight. It should be used for all headings and large numerical data points to reinforce the "precision" narrative. 

**Plus Jakarta Sans** handles all body copy, inputs, and labels. Its slightly wider apertures and contemporary letterforms ensure high legibility in data-dense nutritional tables and long-form advice. 

Key headers should use tight letter-spacing to feel "packed" with energy, while labels use generous tracking and uppercase styling for a disciplined, functional feel.

## Layout & Spacing

The layout follows a **structured 12-column fluid grid** for desktop and a **4-column grid** for mobile. The system relies on a consistent 8px base unit to ensure alignment across complex data visualizations.

On desktop, the layout utilizes generous outer margins (48px) to create a "canvas" feel, with content grouped into logical modules. On mobile, margins tighten to 16px to maximize screen real estate for tracking and lists. Spacing between sections (lg/xl) is intentionally large to prevent the high-energy colors from becoming overwhelming, allowing the UI to "breathe" between data-heavy blocks.

## Elevation & Depth

Visual hierarchy is established through **Tonal Layering and Soft Ambient Shadows**. 

The background is static (#F5F7F8). Interactive elements and primary cards sit on a pure white surface with a very soft, diffused shadow (Blur: 20px, Y: 4px, Opacity: 4% of Midnight Blue). This creates a "lifted" effect that feels light and modern.

To represent "precision," use low-contrast outlines (1px solid #1A2130 at 10% opacity) on container elements. This defines boundaries without adding visual clutter. Deep Midnight Blue is used for "sunken" or "active" states in navigation to provide a grounded, high-contrast anchor to the floating elements.

## Shapes

The shape language is defined by **Moderate Rounding (12px to 16px)**. 

This specific radius ensures that the UI feels approachable and "friendly" without veering into the "bubbly" or juvenile aesthetic of pill-shaped designs. It maintains a sense of architectural structure. 

Large containers like cards and modal overlays should use the 16px radius (`rounded-xl`), while smaller components like buttons and input fields utilize the 12px radius (`rounded-lg`). For internal elements like progress bars or status tags, a smaller 4px radius (`rounded-sm`) maintains the geometric precision.

## Components

### Buttons
Primary buttons are solid **Electric Orange** with white text, utilizing the 12px corner radius. Secondary buttons should use a **Deep Midnight Blue** outline with a 1px stroke. Ghost buttons are reserved for tertiary actions, using the Midnight Blue text at 60% opacity.

### Input Fields
Inputs feature a white background with a subtle 1px border in a cool grey. Focus states transition the border to **Electric Orange** and add a soft orange outer glow. Labels are positioned above the field using `label-lg`.

### Cards
Cards are the primary container for nutritional data. They use a white fill, 16px corner radius, and the ambient shadow defined in the Elevation section. Headers within cards should use **Deep Midnight Blue** for clarity.

### Progress & Data
Progress bars for macro-tracking use the **Teal** for "completed" or "healthy" ranges, and **Coral** for "warning" or "limit" ranges. The background of the track should be a 10% opacity version of the primary Midnight Blue.

### Icons
Icons must be **outlined, minimalist, and geometric**. Use a consistent 2px stroke weight. In active states, icons may transition from Midnight Blue to Electric Orange to signal interactivity.

### Chips/Tags
Use chips for dietary preferences (e.g., "Keto", "High Protein"). These should have a subtle background tint of the accent color (5-10% opacity) with high-contrast text in the solid accent color.