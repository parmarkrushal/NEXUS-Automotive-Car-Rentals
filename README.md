# NEXUS - Automotive & Car Rentals (v17)

Flask + MySQL (XAMPP). Cars, photos, 3D models, hero slider and collections are all managed from the database and the admin dashboard.

## Install (once, for this version)
Run `upgrade_v8.sql` first if you have not already, then `upgrade_v9.sql` (adds the photo gallery table).

1. Replace the project files with this zip (keep your `venv` folder).
2. In phpMyAdmin, open the `nexus_rental` database, go to SQL, paste `upgrade_v8.sql` and run it ONCE.
   It keeps all existing customers, bookings and payments.
3. Start MySQL in XAMPP, then run `start.bat`.

Fresh install instead? Use `schema.sql`, then `seed.py` for the admin.

## Daily use
- Admin login: username `admin`.
- Add a car: Admin > Cars > "Add a new car". Choose the collection (category) from the list, upload a photo, and optionally a .glb 3D model.
- Hero slider: a car appears in the home hero slider only if it has a 3D model AND "Show in hero slider" is ticked. Hero order sets the sequence.
- Fleet: every active car appears in the fleet, grouped by collection. Cars with no 3D model still show with their photo.

## Collections (categories)
Sports, Luxury, SUV, MUV, Off-road, Sedan, Hatchback, Electric, Hybrid.

## Licences and credits
Every 3D model keeps its own licence. The credits are stored per car and listed on `/credits`.
- Porsche 911 GT3 RS, Rolls-Royce Ghost, Honda City, Thar, Innova Zenix, Fortuner: CC BY 4.0 (credit required).
- Hyundai Creta: CC BY-NC 4.0 (non-commercial only).
- BMW M2, Suzuki Swift: CC BY-NC-SA 4.0 (non-commercial, share-alike).
This is a college demo, so non-commercial use is fine.

## Notes
- Specs and daily rates are sample values.
- Uploaded GLB models should be compressed before upload (they load faster). Models over about 5 MB feel slow on phones.
- Photos are shown with a transparent-friendly fit; use PNG or WebP with a clean background for the best look.

## Changes in v10
- Showrooms page removed.
- Navbar: the glass pill sits on the current page and glides from the previous page on a page change. It does not follow the cursor.
- Booking page: photo gallery with thumbnails, hover zoom, a 3D tab, spec table, live total and booked dates.
- Admin: upload several gallery photos per car.

## Changes in v13
- Light / dark toggle in the navbar. The change spreads out from the button as a wave (Chrome and Edge; other browsers fade). The choice is remembered.
- Ctrl+K command palette: pages, cars, booking shortcuts and actions for the logged-in role.
- Booking page: calendar date picker (booked and past days disabled), price breakdown, sticky confirm bar on phones, and similar cars.
- Configurator colours and wheels come from the admin (Admin > Cars).

## Database order for a fresh copy of this version
Run once, in order: `upgrade_v8.sql`, `upgrade_v9.sql`, `upgrade_v10.sql`.

## Changes in v14
- Light/dark toggle: the change now spreads as an irregular ink-blot (Chrome and Edge).
- Hero (section 1): "Good to see you. Welcome to NEXUS." greeting, and a side car (the second hero car) that slides in with its name.
- Car ring: "Welcome to NEXUS" uses the Annnimate text-reveal component (GSAP ScrollTrigger + SplitText).
- Vendor files: GSAP 3.15.1 and Annnimate text-reveal (see static/js/vendor/).

No new database step: v14 only changes front-end files.

## Changes in v15
- 3D models now load in every browser. The meshopt decoder is a local global script (static/js/vendor/meshopt_decoder.js) and each model gets its src only after the decoder is set (data-src in the templates).
- Hero: one text column (label, greeting, title, buttons), the 3D car on the right, specs as a strip at the bottom. The side car is removed.
- Hero entry: the camera starts at the side and glides to the front 3/4 view over about 2.8 s; the text appears after the camera settles.
- Light/dark toggle: the wave is now several ink fragments that grow and merge into the full cover.
- Model tone-mapping set to neutral, exposure 1.15.

No new database step.

## Changes in v16
- Showroom: NEXUS Showroom, SG Highway, Bodakdev, Ahmedabad 380054. Phone +91 6355260000, email showroom@nexus-rentals.com (sample details).
- Booking: choose "Pick up from showroom" (default) or "Delivery to my area". Delivery shows an Ahmedabad area list (Satellite, Bodakdev, Vastrapur, Navrangpura). Other cities are "coming soon".
- Pick-up or delivery area is saved with each booking and shown in My bookings and the admin list.
- Page change: the whole page fades and slides between pages (Chrome and Edge).
- Home: scroll progress line at the top, a slow parallax on the showroom background, and the car rail loops forever.

## Database
Run `upgrade_v11.sql` once (after the earlier upgrades). It adds Delivery_Type and Delivery_Area to Booking.

## Changes in v17
- Services page rebuilt as cards: core rental (showroom pick-up, Ahmedabad delivery, flexible dates, fuel and km terms), add-ons (driver, SVPI airport pick-up, child seat, event package), trust points (verified documents, clean car, transparent pricing, 24/7 helpline), three steps, and FAQ. Prices are sample values.
- Home hero: the text starts together with the 3D model's entry, not after it.
- Booking: the pick-up and delivery options no longer overlap; the Ahmedabad area dropdown appears only for delivery.

No new database step (v11 covers the delivery columns).
