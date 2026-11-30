# CampusFind — Campus Lost & Found Portal

A full-stack individual Web Technology project starter built around the Sai University brief.

## Features included

- Responsive home page with recently reported lost/found items.
- Registration, login, logout and protected account actions.
- Lost/found item reporting with optional image upload.
- Keyword search and category, location/building, listing-type and status filters.
- Date sorting and duplicate-item suggestions (additional features).
- Claim submission with evidence/message.
- Claim review by the listing owner; approve/reject and status tracking.
- Personal dashboard for listings and claims.
- Passcode-gated admin dashboard for listing moderation, claim approval/rejection, item status, student account suspension/restoration and basic statistics.
- MongoDB persistence, REST API, validation, security middleware and seeded sample records.
- Postman collection with more than eight test scenarios.

## Stack

- Frontend: semantic HTML5, CSS3, vanilla JavaScript ES modules / Fetch API.
- Backend: Node.js, Express.
- Database: MongoDB + Mongoose.
- Authentication: bcrypt password hashing + JWT in an HttpOnly cookie.
- Uploads: Multer with Cloudinary storage when configured; local disk fallback for development.

## Requirements

- Node.js 20+
- npm 10+
- MongoDB local instance or MongoDB Atlas database
- Git

## Run locally with Express

1. Copy `backend/.env.example` to `backend/.env`.
2. Set `MONGODB_URI` and a long random `JWT_SECRET`.
3. Set a private `ADMIN_ACCESS_PASSWORD` in `backend/.env`; the passcode is checked by the server and never included in the frontend bundle.
4. Install dependencies from the project root:

   ```bash
   npm install
   ```

5. Seed 10 sample listings:

   ```bash
   npm run seed
   ```

6. Start the server:

   ```bash
   npm run dev
   ```

7. Open `http://localhost:5000`. The Express server serves the frontend and API from the same origin.

## Run with VS Code Live Server

The VS Code workspace settings point Live Server at `backend/public`, where `index.html`, `styles.css`, and `app.js` are stored. Open `backend/public/index.html` and choose **Open with Live Server** (or click **Go Live**). The page opens at `http://127.0.0.1:5500`.

Live Server only serves the frontend. Keep the Express backend running in a separate terminal with `npm run dev`; Live Server sends API requests to port 5000. MongoDB must also be running and configured in `backend/.env` for listings, registration, and other database-backed features. If the backend is off, the CSS still loads but API features cannot work.

For local demo data, set unique `SEED_ADMIN_*` and `SEED_STUDENT_*` values in `backend/.env` and run `npm run seed`. The seed command refuses to run when `NODE_ENV=production`; it never prints passwords. Do not use development seed accounts in a deployed environment.

## Environment variables

See `backend/.env.example`. Never commit `.env`.

## API overview

Base path: `/api`

- `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`, `GET /auth/me`
- `GET /items`, `GET /items/:id`, `POST /items`, `PATCH /items/:id`, `DELETE /items/:id`
- `POST /items/:id/claims`, `GET /claims/mine`, `GET /claims/received`
- `PATCH /claims/:id/review`
- `GET /dashboard/summary`
- `POST /admin/unlock`, `GET /admin/session`, `POST /admin/lock`
- `GET /admin/stats`, `GET /admin/items`, `GET /admin/claims`, `GET /admin/users`
- `PATCH /admin/items/:id/status`, `PATCH /admin/claims/:id/review`, `PATCH /admin/users/:id/status`, `DELETE /admin/items/:id`

See `postman/CampusFind.postman_collection.json` for request examples.

## Roles and permissions

- Student: create and manage their own listings, search all active listings, submit claims, track sent/received claims.
- Listing owner: review claims submitted against their listing.
- Admin: enter the server-configured admin passcode to open the restricted dashboard, then moderate all listings and claims, change item status, suspend or restore student access and view dashboard statistics. The server grants a four-hour HttpOnly admin session and rate-limits passcode attempts.

A user cannot claim their own listing. Students may review claims only for their own listings. Global moderation and account operations are restricted to the passcode-gated admin API; ordinary users cannot perform those operations.

## Deployment notes (Render + MongoDB Atlas + Cloudinary)

The project is deployed at [https://campusfind-6jj3.onrender.com](https://campusfind-6jj3.onrender.com) and its source is public at [https://github.com/santoshreddysantosh288-beep/campusfind](https://github.com/santoshreddysantosh288-beep/campusfind). The Render service connects to MongoDB Atlas using a database user restricted to `readWrite` on the `campusfind` database. Atlas permits the service's two Oregon outbound CIDR ranges; do not replace this policy with `0.0.0.0/0`.

The Render service uses `NODE_ENV=production`, `COOKIE_SECURE=true`, a generated `JWT_SECRET`, and secret `MONGODB_URI` and `ADMIN_ACCESS_PASSWORD` values. Configure `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY` and `CLOUDINARY_API_SECRET` in Render to enable persistent image uploads. Local development uses disk storage when Cloudinary credentials are absent; production image uploads return an error until Cloudinary is configured. The service serves both the web interface and API from the same origin. Its health endpoint is `/api/health`.

Render's free web service can sleep when idle, so the first page load after inactivity may take longer. Admin passcode attempts are rate-limited and a successful unlock expires after four hours. Keep the passcode private and rotate it in the Render environment settings if it is shared beyond the intended administrators.

The local seed command creates ten sample items and development accounts. It intentionally refuses to run in production. Use the Postman collection to exercise the API and record your own actual test results before submission.

## Academic integrity / report

This is a starter implementation. Run it, inspect the code, make it your own, test every feature, and be ready to explain it in the individual viva. Disclose AI assistance as required by your faculty. Do not claim tests passed until you have run them. Use the supplied Sai University report template and fill it with actual screenshots, architecture, test outcomes, deployment URL and references.

The report PDF, editable DOCX, and source diagrams are in the report directory. The draft leaves identity and signature fields blank and marks the Postman cases as pending for the student to execute. Add screenshots from your own session and record the actual test results before final submission.
