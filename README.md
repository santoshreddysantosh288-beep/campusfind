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
- Admin dashboard for listings, claims, user/listing moderation and basic statistics.
- MongoDB persistence, REST API, validation, security middleware and seeded sample records.
- Postman collection with more than eight test scenarios.

## Stack

- Frontend: semantic HTML5, CSS3, vanilla JavaScript ES modules / Fetch API.
- Backend: Node.js, Express.
- Database: MongoDB + Mongoose.
- Authentication: bcrypt password hashing + JWT in an HttpOnly cookie.
- Uploads: Multer local disk storage for development. For production, configure Cloudinary or another persistent object store (Render's local filesystem may be ephemeral).

## Requirements

- Node.js 20+
- npm 10+
- MongoDB local instance or MongoDB Atlas database
- Git

## Run locally with Express

1. Copy `backend/.env.example` to `backend/.env`.
2. Set `MONGODB_URI` and a long random `JWT_SECRET`.
3. Install dependencies from the project root:

   ```bash
   npm install
   ```

4. Seed 10 sample listings:

   ```bash
   npm run seed
   ```

5. Start the server:

   ```bash
   npm run dev
   ```

6. Open `http://localhost:5000`. The Express server serves the frontend and API from the same origin.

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
- `GET /admin/stats`, `GET /admin/items`, `GET /admin/claims`
- `PATCH /admin/items/:id/status`, `DELETE /admin/items/:id`

See `postman/CampusFind.postman_collection.json` for request examples.

## Roles and permissions

- Student: create and manage their own listings, search all active listings, submit claims, track sent/received claims.
- Listing owner: review claims submitted against their listing.
- Admin: moderate all listings and claims, view dashboard statistics.

A user cannot claim their own listing. Claim approval/rejection is restricted to the owner of the listing or an admin.

## Deployment notes (Render + MongoDB Atlas)

1. Push this repository to GitHub.
2. Create a MongoDB Atlas cluster and database user. Add the Render outbound access policy required by your Atlas network configuration (for a class project, Atlas `0.0.0.0/0` is convenient but less restrictive; use stronger network controls when possible).
3. Create a Render Web Service connected to the GitHub repository.
4. Build command: `npm install`
5. Start command: `npm start`
6. Set environment variables in Render: `NODE_ENV=production`, `MONGODB_URI`, `JWT_SECRET`, `CLIENT_ORIGIN` (your deployed URL), `COOKIE_SECURE=true`.
7. For reliable image storage, connect Cloudinary (or another object store) before using uploads in production. Current local uploads are suitable for local development only.
8. Verify the deployed site and API, then update the Postman environment and collect genuine test evidence.

No external service account, database, GitHub repository, or deployment has been created by this starter. Codex must use your authenticated CLI sessions and ask you only when a browser/device authentication step is required.

## Academic integrity / report

This is a starter implementation. Run it, inspect the code, make it your own, test every feature, and be ready to explain it in the individual viva. Disclose AI assistance as required by your faculty. Do not claim tests passed until you have run them. Use the supplied Sai University report template and fill it with actual screenshots, architecture, test outcomes, deployment URL and references.
