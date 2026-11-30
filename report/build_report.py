from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report"
IMG = OUT / "images"
IMG.mkdir(parents=True, exist_ok=True)
FONT = r"C:\Windows\Fonts\arial.ttf"
BOLD = r"C:\Windows\Fonts\arialbd.ttf"
NAVY, TEAL, PALE, INK, GRAY = "#102437", "#174962", "#EAF3F6", "#17212B", "#52616D"
WHITE, BORDER = "#FFFFFF", "#90AAB6"

def fnt(size, bold=False):
    p = BOLD if bold else FONT
    return ImageFont.truetype(p, size) if Path(p).exists() else ImageFont.load_default()

def wrap(draw, text, face, width):
    lines, current = [], ""
    for word in text.split():
        candidate = (current + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=face)[2] <= width:
            current = candidate
        else:
            if current: lines.append(current)
            current = word
    if current: lines.append(current)
    return lines

def box(draw, xy, title, body, fill=PALE, accent="#52B7C7"):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=22, fill=fill, outline=BORDER, width=3)
    draw.rounded_rectangle((x1, y1, x1+13, y2), radius=6, fill=accent)
    y = y1 + 23
    tf, bf = fnt(27, True), fnt(19)
    for line in wrap(draw, title, tf, x2-x1-48):
        draw.text((x1+30, y), line, font=tf, fill=INK); y += 34
    y += 9
    for line in body.split("\n"):
        for ln in wrap(draw, line, bf, x2-x1-48):
            draw.text((x1+30, y), ln, font=bf, fill=GRAY); y += 25

def arrow(draw, a, b, label=None):
    import math
    x1, y1 = a; x2, y2 = b
    draw.line((x1, y1, x2, y2), fill=TEAL, width=5)
    ang, length = math.atan2(y2-y1, x2-x1), 18
    points = [(x2,y2), (x2-length*math.cos(ang-.55), y2-length*math.sin(ang-.55)),
              (x2-length*math.cos(ang+.55), y2-length*math.sin(ang+.55))]
    draw.polygon(points, fill=TEAL)
    if label:
        face = fnt(16, True); width = draw.textbbox((0,0),label,font=face)[2]
        mx, my = (x1+x2)//2, (y1+y2)//2
        draw.rounded_rectangle((mx-width//2-7,my-26,mx+width//2+7,my-4),radius=5,fill=WHITE)
        draw.text((mx-width//2,my-26),label,font=face,fill=TEAL)

def make_diagram(filename, title, painter):
    im = Image.new("RGB", (1500, 760), WHITE); d = ImageDraw.Draw(im)
    d.text((45, 27), title, font=fnt(36, True), fill=NAVY)
    painter(d)
    im.save(IMG/filename, dpi=(180,180))

def architecture(d):
    box(d,(45,170,365,480),"Student browser","Responsive HTML, CSS and JavaScript\nFetch API and secure cookies.")
    box(d,(565,155,915,500),"Express application","Static site and REST routes\nAuthentication and authorization\nValidation and error handling.",fill="#EAF3F6")
    box(d,(1100,80,1450,300),"MongoDB Atlas","Users, item listings and claims\nPersistent document storage.",fill="#F1F2FA",accent="#6976B8")
    box(d,(1100,420,1450,645),"Cloudinary","Server-side image upload stream\nSecure URL stored with listing.",fill="#FFF5E9",accent="#E2A55F")
    arrow(d,(365,265),(565,265),"HTTPS / same origin")
    arrow(d,(915,235),(1100,190),"Mongoose")
    arrow(d,(915,415),(1100,525),"upload_stream")
    arrow(d,(1100,260),(915,325),"documents")
    arrow(d,(1100,555),(915,460),"secure URL")
    d.text((45,625),"Render hosts the web interface and API. Connection strings and service credentials are environment variables.",font=fnt(20),fill=GRAY)

def workflow(d):
    box(d,(45,130,350,305),"1. Discover","Search by keyword, type, category and location.")
    box(d,(420,130,730,305),"2. Report","Signed-in student creates a lost or found listing.",fill="#EAF3F6")
    box(d,(800,130,1110,305),"3. Claim","Another student sends a message and evidence.",fill="#F1F2FA",accent="#6976B8")
    box(d,(1180,130,1450,305),"4. Review","Owner/admin reviews; approval sets claimed.",fill="#FFF5E9",accent="#E2A55F")
    arrow(d,(350,215),(420,215)); arrow(d,(730,215),(800,215)); arrow(d,(1110,215),(1180,215))
    box(d,(280,445,670,625),"Admin access","Server passcode unlocks a short-lived HttpOnly session.",fill="#EAF3F6")
    box(d,(800,445,1210,625),"Admin operations","Moderate listings and claims, item status, student access and statistics.",fill="#EAF3F6")
    arrow(d,(670,535),(800,535),"restricted routes")
    d.text((45,700),"Listing images go to Cloudinary when configured; record data remains in MongoDB.",font=fnt(20),fill=GRAY)

def data_model(d):
    box(d,(45,150,430,545),"USER","name\nemail (unique)\npasswordHash\nrole, isActive\ntimestamps")
    box(d,(555,150,950,545),"ITEM","title, type, category\ndescription, location\ndateOccurred, imageUrl\nstatus\nowner → User",fill="#EAF3F6")
    box(d,(1075,150,1450,545),"CLAIM","item → Item\nclaimant → User\nmessage, evidence\nstatus, reviewedAt\nunique item + claimant",fill="#F1F2FA",accent="#6976B8")
    arrow(d,(430,285),(555,285),"1 → many")
    arrow(d,(950,285),(1075,285),"1 → many")
    arrow(d,(430,440),(1075,440),"claimant 1 → many")
    d.text((45,635),"Mongoose schemas define collections, enumerations, indexes, timestamps and ObjectId references.",font=fnt(20),fill=GRAY)

make_diagram("architecture.png","CampusFind deployment architecture",architecture)
make_diagram("workflow.png","Listing and recovery workflow",workflow)
make_diagram("data_model.png","MongoDB data model",data_model)

def shading(cell, color):
    pr=cell._tc.get_or_add_tcPr(); node=pr.find(qn("w:shd"))
    if node is None: node=OxmlElement("w:shd"); pr.append(node)
    node.set(qn("w:fill"),color.replace("#",""))

def margins(cell, top=100, start=120, bottom=100, end=120):
    pr=cell._tc.get_or_add_tcPr(); mar=pr.first_child_found_in("w:tcMar")
    if mar is None: mar=OxmlElement("w:tcMar"); pr.append(mar)
    for side,val in (("top",top),("start",start),("bottom",bottom),("end",end)):
        el=mar.find(qn("w:"+side))
        if el is None: el=OxmlElement("w:"+side); mar.append(el)
        el.set(qn("w:w"),str(val)); el.set(qn("w:type"),"dxa")

def table_borders(table):
    pr=table._tbl.tblPr; borders=pr.first_child_found_in("w:tblBorders")
    if borders is None: borders=OxmlElement("w:tblBorders"); pr.append(borders)
    for edge in ("top","left","bottom","right","insideH","insideV"):
        el=borders.find(qn("w:"+edge))
        if el is None: el=OxmlElement("w:"+edge); borders.append(el)
        el.set(qn("w:val"),"single"); el.set(qn("w:sz"),"6"); el.set(qn("w:color"),"D9D9D9")

def table_header(row):
    pr=row._tr.get_or_add_trPr(); el=OxmlElement("w:tblHeader"); el.set(qn("w:val"),"true"); pr.append(el)

def format_table(table, widths, size=9.5):
    table.alignment=WD_TABLE_ALIGNMENT.CENTER; table.autofit=False; table_borders(table); table_header(table.rows[0])
    for ri,row in enumerate(table.rows):
        for ci,cell in enumerate(row.cells):
            cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; margins(cell)
            cell.width=Inches(widths[ci])
            if ri==0: shading(cell,TEAL)
            elif ri%2==0: shading(cell,"F2F7F9")
            for p in cell.paragraphs:
                p.paragraph_format.space_after=Pt(2); p.paragraph_format.line_spacing=1.08
                for r in p.runs:
                    r.font.name="Times New Roman"; r.font.size=Pt(size)
                    if ri==0: r.bold=True; r.font.color.rgb=RGBColor(255,255,255)

def add_table(doc, headers, rows, widths, size=9.5):
    t=doc.add_table(rows=1, cols=len(headers))
    for c,x in zip(t.rows[0].cells,headers): c.text=str(x)
    for row in rows:
        cells=t.add_row().cells
        for c,x in zip(cells,row): c.text=str(x)
    format_table(t,widths,size)
    doc.add_paragraph().paragraph_format.space_after=Pt(2)
    return t

def field(run, instruction):
    begin=OxmlElement("w:fldChar"); begin.set(qn("w:fldCharType"),"begin")
    text=OxmlElement("w:instrText"); text.set(qn("xml:space"),"preserve"); text.text=instruction
    sep=OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"),"separate")
    value=OxmlElement("w:t"); value.text="1"
    end=OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"),"end")
    run._r.extend([begin,text,sep,value,end])

def para(doc,text):
    p=doc.add_paragraph(text); p.paragraph_format.space_after=Pt(6); p.paragraph_format.line_spacing=1.32
    return p

def heading(doc,text,level=1):
    p=doc.add_heading(text,level=level); p.paragraph_format.keep_with_next=True
    return p

def bullets(doc, items):
    for item in items:
        p=doc.add_paragraph(style="List Bullet"); p.paragraph_format.space_after=Pt(3); p.add_run(item)

def figure(doc,name,caption,width=6.15):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(1)
    pic=p.add_run().add_picture(str(IMG/name),width=Inches(width))
    pic._inline.docPr.set("descr",caption)
    cp=doc.add_paragraph(caption,style="Caption"); cp.alignment=WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.keep_with_next=False

def page(doc): doc.add_page_break()

doc=Document(); sec=doc.sections[0]
sec.page_width=Inches(8.27); sec.page_height=Inches(11.69)
sec.top_margin=Inches(.82); sec.bottom_margin=Inches(.82); sec.left_margin=Inches(1.15); sec.right_margin=Inches(.9)
normal=doc.styles["Normal"]; normal.font.name="Times New Roman"; normal.font.size=Pt(12); normal.font.color.rgb=RGBColor(25,33,40)
normal.paragraph_format.space_after=Pt(6); normal.paragraph_format.line_spacing=1.32
for name,size in (("Title",26),("Heading 1",16),("Heading 2",13)):
    st=doc.styles[name]; st.font.name="Times New Roman"; st.font.size=Pt(size); st.font.bold=True; st.font.color.rgb=RGBColor(0,0,0)
    st.paragraph_format.space_before=Pt(12 if name!="Title" else 0); st.paragraph_format.space_after=Pt(7); st.paragraph_format.keep_with_next=True
doc.styles["Caption"].font.name="Times New Roman"; doc.styles["Caption"].font.size=Pt(10); doc.styles["Caption"].font.italic=True
hp=sec.header.paragraphs[0]; hp.alignment=WD_ALIGN_PARAGRAPH.RIGHT
r=hp.add_run("CAMPUSFIND  |  FULL STACK PROJECT REPORT"); r.font.name="Times New Roman"; r.font.size=Pt(8); r.font.color.rgb=RGBColor(90,100,108)
fp=sec.footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=fp.add_run("Sai University  ·  Academic Session 2026–2027  ·  Page "); r.font.name="Times New Roman"; r.font.size=Pt(8)
field(fp.add_run(),"PAGE")

# Cover page
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(70)
r=p.add_run("◉  CAMPUSFIND"); r.bold=True; r.font.name="Arial"; r.font.size=Pt(22); r.font.color.rgb=RGBColor(23,73,98)
p=doc.add_paragraph(style="Normal"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(28)
r=p.add_run("Campus Lost and Found Portal"); r.font.name="Times New Roman"; r.font.size=Pt(26); r.font.bold=True; r.font.color.rgb=RGBColor(0,0,0)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run("Full Stack Development Project Report"); r.font.size=Pt(16); r.font.color.rgb=RGBColor(70,80,88)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(30)
p.add_run("Submitted in partial fulfilment of the requirements for the\nBachelor of Technology (B.Tech) – Third Semester").bold=True
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(28)
p.add_run("Submitted by\nStudent Name: ____________________________________\nRoll Number: _____________________________________\nSection / Group: __________________________________")
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(18)
p.add_run("Submitted to\nFaculty Name: _____________________________________\nDepartment: School of Computing and Data Science")
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(24)
p.add_run("SAI UNIVERSITY\nAcademic Session 2026–2027\n30 November 2026").bold=True
page(doc)

heading(doc,"CERTIFICATE")
para(doc,"This is to certify that the project report entitled “Campus Lost and Found Portal (CampusFind)” has been prepared and submitted by the student named below as part of the B.Tech Third Semester Web Technology and Internet Programming course. The report describes an individual full-stack project developed against the course brief.")
for label in ("Student Name","Roll Number","Faculty Signature","Faculty Name","Date","Department"):
    para(doc,label+": ______________________________________________")
page(doc)

heading(doc,"DECLARATION")
para(doc,"I declare that the project entitled “Campus Lost and Found Portal (CampusFind)” is my individual course project. I have identified the software, cloud services, and references used in this work. I will review and understand the submitted code, complete the required API testing, add my own project screenshots, and disclose AI assistance according to the university’s academic-integrity requirements.")
for label in ("Student Name","Roll Number","Student Signature","Date"):
    para(doc,label+": ______________________________________________")
page(doc)

heading(doc,"ACKNOWLEDGEMENT")
para(doc,"I acknowledge the Web Technology and Internet Programming project brief and the guidance provided by the School of Computing and Data Science, Sai University. I also acknowledge the official documentation for Node.js, Express, MongoDB, Mongoose, Cloudinary, and Render consulted while implementing and documenting the application. AI tools assisted with code review, implementation changes, and report drafting; I will make the disclosure required by the course.")
para(doc,"Student Name: ______________________________________________")
page(doc)

heading(doc,"ABSTRACT")
para(doc,"CampusFind is a responsive web portal for reporting lost and found belongings within a university campus. It gives students a central place to browse recent listings, search by keyword and campus location, filter by item category and listing type, submit a recovery claim, and follow their own listings and claims. A listing owner can review claims on their item. A separate administrator area is protected by a server-configured passcode and supports listing moderation, claim review, item status changes, student account suspension or restoration, and summary statistics. The interface is built with HTML, CSS, and browser JavaScript. A Node.js and Express server provides the API, Mongoose stores users, listings, and claims in MongoDB Atlas, and Cloudinary stores uploaded listing images. Render hosts the web application and API from one service, and the source is maintained in a public GitHub repository. The homepage was visually inspected on the live deployment and displayed the intended dark space-themed design. At that time, the production database contained no listings, so the recent-listings area showed its empty state. The supplied Postman collection has not been run; API test outcomes remain for the student to complete. The project therefore provides a deployable full-stack implementation, with user-run functional verification and report screenshots still to be added before final submission.")
page(doc)

heading(doc,"TABLE OF CONTENTS")
toc_labels=["Certificate","Declaration","Acknowledgement","Abstract","Chapter 1  Introduction","Chapter 2  Objectives and Scope","Chapter 3  Requirements","Chapter 4  Technologies Used","Chapter 5  System Design and Architecture","Chapter 6  Implementation","Chapter 7  Screenshots and Results","Chapter 8  Testing","Chapter 9  Conclusion and Future Scope","Chapter 10  References"]
toc_marks=["TOC_CERT","TOC_DECL","TOC_ACK","TOC_ABS","TOC_1","TOC_2","TOC_3","TOC_4","TOC_5","TOC_6","TOC_7","TOC_8","TOC_9","TOC_10"]
toc=doc.add_table(rows=1,cols=2); toc.rows[0].cells[0].text="Chapter / Section"; toc.rows[0].cells[1].text="Page"
for label,mark in zip(toc_labels,toc_marks):
    cells=toc.add_row().cells; cells[0].text=label; cells[1].text=mark
format_table(toc,[5.45,.65],10)
para(doc,"Deployment")
p=doc.add_paragraph("Live website: https://campusfind-6jj3.onrender.com")
p=doc.add_paragraph("Public GitHub repository: https://github.com/santoshreddysantosh288-beep/campusfind")
page(doc)

heading(doc,"CHAPTER 1: INTRODUCTION")
heading(doc,"1.1 Project Overview",2)
para(doc,"CampusFind is a full-stack lost-and-found portal for a university community. Students can report an item they lost or found, browse listings, and submit a claim that explains why an item belongs to them. Listing owners review claims for their own items. Administrators can use a separate protected dashboard to moderate campus-wide records and accounts.")
para(doc,"The application is served by an Express web server. The same service delivers the frontend and JSON API, while MongoDB stores application records. Optional image uploads are sent by the server to Cloudinary and the returned secure URL is saved with the listing.")
heading(doc,"1.2 Problem Statement",2)
para(doc,"Lost items are often reported informally in group chats, notice boards, or word of mouth. These channels are difficult to search and do not provide a consistent way to verify a claimant or track whether an item has been returned. CampusFind organizes the information into searchable listings and records claims and review outcomes.")
heading(doc,"1.3 Project Scope",2)
para(doc,"The implemented scope includes a responsive public home and explore experience, student registration and login, listing creation and editing, keyword and attribute filters, claim submission and review, a personal dashboard, passcode-gated administration, MongoDB persistence, optional Cloudinary images, and cloud deployment.")
para(doc,"The current release does not include email or SMS notifications, institutional single sign-on, automated identity verification, or a self-service administrator account workflow. The production database was observed with no listing records at the time the homepage was reviewed. The development seed script contains ten sample items but refuses to run when NODE_ENV is production.")

page(doc); heading(doc,"CHAPTER 2: OBJECTIVES AND SCOPE")
heading(doc,"2.1 Objectives",2)
bullets(doc,["Build a responsive campus portal for lost and found item listings.","Persist student, listing, and claim records in MongoDB.","Provide keyword, type, category, location and date filters.","Support claim submission and owner or administrator review.","Restrict global moderation to a server-verified administrator passcode session.","Deploy the application and maintain its source in a public Git repository."])
heading(doc,"2.2 Intended Users",2)
add_table(doc,["User","Responsibilities"],[("Visitor","Browse public listings and search open items."),("Student","Register, log in, report items, manage own listings, submit claims and view their dashboard."),("Listing owner","Review claims submitted against listings they own."),("Administrator","Unlock restricted administration, moderate listings and claims, update item status, manage student access and view statistics.")],[1.4,4.7],9.7)
heading(doc,"2.3 Main Features",2)
bullets(doc,["Recently reported items and a searchable explore page.","Filters for lost or found type, category, location, status, and date ordering.","Listing forms with optional image upload.","Claim messages and evidence with review status tracking.","Personal dashboard for listings and sent or received claims.","Admin passcode gate, short-lived restricted session, moderation, and statistics.","Additional features: date sorting and duplicate-item suggestions."])

page(doc); heading(doc,"CHAPTER 3: REQUIREMENTS")
heading(doc,"3.1 Hardware Requirements",2)
para(doc,"Development was carried out on a Windows laptop. The exact processor and memory configuration was not recorded. A standard laptop or desktop with a modern dual-core processor, at least 4 GB RAM, and reliable internet access is suitable for development and browser use.")
heading(doc,"3.2 Software Requirements",2)
add_table(doc,["Software","Version / use"],[("Operating system","Windows development environment; hardware details not recorded."),("Editor and browser","Visual Studio Code and Microsoft Edge."),("Runtime","Node.js 24.21.0 and npm 11.19.0 recorded in the development environment."),("Version control","Git 2.56.1; public GitHub repository."),("Backend / data","Express 4, Mongoose 8, MongoDB Atlas."),("Cloud services","Render web service and Cloudinary image storage.")],[1.6,4.5],9.5)
heading(doc,"3.3 Functional Requirements",2)
bullets(doc,["Visitors can view and search public listings.","Students can register and authenticate with email and password.","Authenticated students can create, edit, and delete their own listings.","A student can submit one claim per item with a message and optional evidence.","The listing owner can approve or reject claims; approval changes the item to claimed and rejects other pending claims.","An administrator can moderate listings, review claims, change item status, suspend or restore student accounts, and view summary counts.","Listing images can be stored in Cloudinary when service credentials are configured."])
heading(doc,"3.4 Non-functional Requirements",2)
para(doc,"The interface should adapt to common screen sizes and present readable feedback. Server-side validation and authorization protect write operations. Passwords are hashed before storage; session tokens use HttpOnly cookies; the admin passcode is read from server configuration and is not delivered to browser code. Service credentials stay outside the public repository. Search and list endpoints return a bounded number of records.")

page(doc); heading(doc,"CHAPTER 4: TECHNOLOGIES USED")
heading(doc,"4.1 Frontend Technologies",2)
para(doc,"The frontend uses semantic HTML5, responsive CSS, and ES modules written in vanilla JavaScript. The browser uses Fetch to communicate with JSON endpoints. The interface includes the dark space-themed hero, navigation, search field, listing cards, report forms, dashboard, and administrative view.")
heading(doc,"4.2 Backend Technologies",2)
para(doc,"Node.js runs the server-side JavaScript. Express defines the static-file service and REST routes for authentication, items, claims, dashboard summaries, and administration. Middleware provides cookie parsing, JSON parsing, security headers, origin policy, request logging, and rate limits. Bcrypt hashes account passwords and signed JSON Web Tokens are stored in HttpOnly cookies.")
heading(doc,"4.3 Database",2)
para(doc,"MongoDB Atlas stores users, items, and claims. Mongoose schemas define fields, enumerated values, timestamps, indexes, and references. Password hashes are excluded from ordinary user queries. Item and claim documents reference their owners, claimants, and related listing. A compound unique index prevents duplicate claims for the same item and claimant.")
heading(doc,"4.4 Development Tools and Libraries",2)
add_table(doc,["Tool / library","Purpose"],[("Express, Mongoose","HTTP routing and MongoDB object modeling."),("bcryptjs, jsonwebtoken, cookie-parser","Password hashing, signed sessions, and cookie handling."),("Helmet, CORS, express-rate-limit","Security headers, origin policy, and request limits."),("Multer, Cloudinary SDK","Image validation and server-side upload to persistent media storage."),("Render, MongoDB Atlas","Application hosting and managed persistent database."),("Git, GitHub","Source history and public repository.")],[2.1,4.0],9.3)

page(doc); heading(doc,"CHAPTER 5: SYSTEM DESIGN AND ARCHITECTURE")
heading(doc,"5.1 System Architecture",2)
figure(doc,"architecture.png","Figure 5.1. Frontend, Express service, MongoDB Atlas, and Cloudinary data paths.")
para(doc,"The browser loads the frontend from Render and sends same-origin requests to Express. The server validates each request, applies authentication or admin-session middleware as required, then reads or writes MongoDB through Mongoose. If a listing contains an image and Cloudinary is configured, the server uploads it and saves the secure URL with the item.")
heading(doc,"5.2 Data Flow and Workflow",2)
figure(doc,"workflow.png","Figure 5.2. Student listing and claim lifecycle with the separate administrator path.")
para(doc,"A student searches public records, then authenticates to report an item or submit a claim. The claim is linked to the item and claimant and starts pending. The owner can review it; an approved claim changes the item to claimed and rejects other pending claims. Global administrative operations require a separate passcode session.")
heading(doc,"5.3 Database Design",2)
figure(doc,"data_model.png","Figure 5.3. Main MongoDB collections and their ObjectId references.")
para(doc,"User records contain display name, unique email, password hash, role, and active state. Item records contain title, type, category, description, location, occurrence date, optional image URL, status, and owner reference. Claim records contain item and claimant references, message, optional evidence, status, and review time. All three schemas use timestamps.")
heading(doc,"5.4 Module Description",2)
add_table(doc,["Module","Main responsibility"],[("Authentication","Register, log in, expose current user, and clear session cookie on logout."),("Items","Search public listings; create, update, delete, and retrieve items; submit a claim."),("Claims","List claims sent or received and review a pending claim as owner."),("Dashboard","Summarize a signed-in student's listings and claim activity."),("Admin","Passcode unlock/lock, statistics, global moderation, item and account status."),("Image storage","Validate image type and size; use Cloudinary in deployment and local disk in development.")],[1.4,4.7],9.0)

page(doc); heading(doc,"CHAPTER 6: IMPLEMENTATION")
heading(doc,"6.1 Frontend Implementation",2)
para(doc,"The frontend is served from backend/public. Fragment navigation displays home, explore, report, login, registration, dashboard, and admin views without separate server-rendered templates. The recently reported area renders an empty state when the API returns no listings. Search parameters are sent to the item listing endpoint.")
heading(doc,"6.2 Backend Implementation",2)
para(doc,"The Express application connects to MongoDB before listening on its configured port. It serves API routes under /api and public files from the same origin. Listing and claim mutations validate required data and check ownership. A global API rate limit and a stricter admin-unlock limit reduce repeated requests.")
add_table(doc,["Route group","Examples of operations"],[("/api/auth","register, login, logout, current user"),("/api/items","list/search, details, create, update, delete, submit claim"),("/api/claims","claims sent, claims received, owner review"),("/api/dashboard","current user summary"),("/api/admin","unlock/session/lock, statistics, global listing and claim review, account status")],[1.4,4.7],9.3)
heading(doc,"6.3 Database Connectivity",2)
para(doc,"The application reads MONGODB_URI from its environment. Render connects to the Atlas database using that private setting. The database access policy is restricted to the Render service network range. The development seed script can create ten sample listings with separate development credentials and aborts in production.")
heading(doc,"6.4 Key Functionalities and Security",2)
bullets(doc,["Registration hashes passwords with bcrypt before saving user records. Login issues a signed cookie with HttpOnly, SameSite, and deployment-secure settings.","The admin passcode is checked on the server using a timing-safe comparison. A successful unlock creates an HttpOnly, SameSite=Strict cookie scoped to /api/admin that expires after four hours. Unlock attempts are rate-limited.","Admin routes apply the access gate before statistics, moderation, account status, or deletion operations. Student listing and claim permissions remain constrained to their owners.","Multer accepts JPEG, PNG, WebP, or GIF images up to 5 MB. Configured production images upload to Cloudinary from server memory; development can fall back to local disk storage."])

page(doc); heading(doc,"CHAPTER 7: SCREENSHOTS AND RESULTS")
heading(doc,"7.1 Application Screenshots",2)
para(doc,"The deployed home page was opened in Microsoft Edge during report preparation. The dark space-themed hero, CampusFind navigation, search control, and recently reported section rendered. No listing records were present in the production database at that time, so the section displayed its empty-state message. The live page is available at https://campusfind-6jj3.onrender.com.")
para(doc,"The supplied template asks for clear screenshots of the actual application. Add full-screen screenshots after logging in and creating demonstration records: the deployed home page with listings, explore filters and listing details, report form, student dashboard and claim review, and the admin passcode gate and dashboard. Keep passwords, API keys, and personal contact data out of screenshots.")
heading(doc,"7.2 Output and Results",2)
para(doc,"The Render deployment served the frontend and same-origin API structure. The homepage visually showed the requested space-themed interface. The public repository is available at https://github.com/santoshreddysantosh288-beep/campusfind. Cloudinary settings are present in Render; no production image upload was submitted, so the upload path still needs a user-run functional check.")
add_table(doc,["Observed item","Result"],[("Live website","Opened and visually observed; landing page rendered."),("Recent listings","Empty state; no production listings existed at inspection time."),("Admin view","Passcode gate is present; the passcode is not included in this report."),("Cloudinary upload","Service configuration is present; an upload was not submitted or verified."),("Public source","GitHub repository is public and contains the deployed project source.")],[1.75,4.35],9.2)

page(doc); heading(doc,"CHAPTER 8: TESTING")
heading(doc,"8.1 Testing Approach",2)
para(doc,"No Postman or API test requests were run, as requested by the student. The student should import the project collection, execute the required positive and negative cases, record the actual response and status for each, and replace the pending rows below with the observed result. During implementation, JavaScript syntax and Git diff whitespace checks were completed. The deployed homepage was visually inspected; this rendering observation is not a substitute for functional API testing.")
heading(doc,"8.2 Test Cases",2)
tests=[
("TC-01","Register with valid and invalid data","Valid account created; invalid input receives an error.","Not run; enter observed response.","Pending"),
("TC-02","Log in with valid and invalid credentials","Valid user receives a session; invalid credentials are rejected.","Not run; enter observed response.","Pending"),
("TC-03","Retrieve item collection and a listing detail","List and detail data contain expected fields.","Not run; enter observed response.","Pending"),
("TC-04","Create or update listing with valid and invalid fields","Valid owner action is saved; invalid input is rejected.","Not run; enter observed response.","Pending"),
("TC-05","Submit claim as another signed-in student","One claim is created with pending status.","Not run; enter observed response.","Pending"),
("TC-06","Review a pending claim as the listing owner","Claim changes state; approval updates item status.","Not run; enter observed response.","Pending"),
("TC-07","Attempt a protected operation without login or admin unlock","Request is denied without the required session.","Not run; enter observed response.","Pending"),
("TC-08","Upload a supported listing image","Cloudinary returns a secure URL saved with the listing.","Not run; enter observed response.","Pending")]
add_table(doc,["Test ID","Test / input","Expected result","Actual result","Status"],tests,[.55,1.45,1.68,1.72,.7],7.7)
para(doc,"The actual-result and status columns intentionally remain pending. Do not mark a case passed until its request has been executed and verified.")

page(doc); heading(doc,"CHAPTER 9: CONCLUSION AND FUTURE SCOPE")
heading(doc,"9.1 Conclusion",2)
para(doc,"CampusFind implements the main flow of a campus lost-and-found portal: persistent listing records, search, student claims, owner review, a student dashboard, and global administration behind a passcode gate. The frontend, Express API, Atlas database, image-storage integration, Render service, and public GitHub repository form a deployed full-stack application. The live homepage was visually inspected and showed the requested space-themed interface.")
heading(doc,"9.2 Limitations",2)
bullets(doc,["Postman and API functional test cases have not been run; outcomes must be completed by the student.","The production database showed an empty listing state during inspection; development seed data is not copied into production.","Cloudinary is configured, but a production image upload was not executed during this work.","The admin gate uses a shared server-side passcode and four-hour session; it is not a separate administrator login or user-management workflow.","The free Render service may sleep when idle, so its first request after inactivity can take longer."])
heading(doc,"9.3 Future Scope",2)
bullets(doc,["Add email or campus-identity verification and recovery notifications.","Add an audit log for administrative actions and configurable administrator accounts.","Add pagination and richer filters for large listing collections.","Add image cleanup and retention policies with Cloudinary transformations.","Add accessibility review and automated tests after the required Postman cases are completed."])

page(doc); heading(doc,"CHAPTER 10: REFERENCES")
heading(doc,"10.1 References",2)
refs=[
"Sai University, School of Computing and Data Science. “Web Technology and Internet Programming – Individual Project: Campus Lost and Found Portal.” Academic Year 2026–2027, supplied project brief, 2 pp.",
"Sai University. “Full Stack Development Project Report Template.” B.Tech Third Semester, Academic Session 2026–2027, supplied report template, 14 pp.",
"Node.js. “Introduction to Node.js.” https://nodejs.org/learn/getting-started/introduction-to-nodejs (accessed 30 November 2026).",
"Express.js. “Routing.” https://expressjs.com/en/4x/guide/routing/ (accessed 30 November 2026).",
"Mongoose. “Schemas.” https://mongoosejs.com/docs/guide.html (accessed 30 November 2026).",
"MongoDB. “Getting Started with MongoDB.” https://www.mongodb.com/docs/manual/tutorial/getting-started/ (accessed 30 November 2026).",
"Cloudinary. “Node.js Image and Video Upload.” https://cloudinary.com/documentation/node_image_and_video_upload (accessed 30 November 2026).",
"Render. “Deploy a Node Express App.” https://render.com/docs/deploy-node-express-app (accessed 30 November 2026).",
"GitHub. “About repositories.” https://docs.github.com/en/repositories/creating-and-managing-repositories/about-repositories (accessed 30 November 2026)."]
for ref in refs: para(doc,ref)
heading(doc,"10.2 AI Assistance Disclosure",2)
para(doc,"AI assistance was used to review and modify portions of the starter code, troubleshoot the live-server styling issue, implement administration and Cloudinary integration changes, and prepare this report draft. The student must review the implementation, complete the required Postman tests, personalize the report, and disclose assistance in the form required by the course.")
heading(doc,"Submission Checklist",2)
bullets(doc,["Fill in student, roll number, section/group, and faculty fields; complete certificate and declaration signatures as applicable.","Insert screenshots from your own browser session and remove private information from them.","Run the required Postman cases yourself and replace Pending rows with actual results.","Review the source code and be prepared to explain its routes, data model, and security decisions."])

doc.core_properties.title="CampusFind Full Stack Project Report"
doc.core_properties.subject="Campus lost and found portal"
doc.core_properties.author=""
path=OUT/"CampusFind_Project_Report.docx"; doc.save(path)
print("created",path)
