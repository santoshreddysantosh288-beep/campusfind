# Assignment feature traceability

| Assignment requirement | CampusFind implementation |
|---|---|
| Responsive home and recent items | `backend/public/index.html`, `styles.css`, `app.js` |
| Registration, login, logout, protected access | `routes/auth.js`, `middleware/auth.js` |
| Lost/found form and optional image | `routes/items.js`, `reportView()` |
| Keyword, category, location and type filters | `GET /api/items`, `exploreView()` |
| Claim submit/review/approve/reject/status | `routes/items.js`, `routes/claims.js` |
| Personal listings and claims dashboard | `routes/dashboard.js`, `dashboardView()` |
| Admin management and statistics | `routes/admin.js`, `adminView()` |
| MongoDB CRUD | Mongoose models and Express routes |
| Additional feature | date sorting and possible duplicate suggestions |
| At least 10 sample items | `src/seed.js` |
| Postman evidence | `postman/CampusFind.postman_collection.json` |

## Before submission
- Execute the Postman requests; record actual status codes and responses.
- Add any faculty-approved additional feature requirement if the instructor assigns a different one.
- Capture real application screenshots and add them to the report.
- Fill student/faculty identity fields yourself.
- Verify every item in the Sai University report checklist.
