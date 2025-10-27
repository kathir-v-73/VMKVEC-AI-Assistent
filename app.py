import streamlit as st
import json
import os
from pathlib import Path
from datetime import datetime
import speech_recognition as sr
from gtts import gTTS
import tempfile
import uuid
import sqlite3
import hashlib
import time
import groq
import base64
import requests
from bs4 import BeautifulSoup
from datetime import timedelta

# -----------------------
# Database Setup for Authentication
# -----------------------
def init_db():
    """Initialize SQLite database for user authentication"""
    conn = sqlite3.connect('users.db', check_same_thread=False)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def create_user(username, email, password):
    """Create a new user in the database"""
    conn = sqlite3.connect('users.db', check_same_thread=False)
    c = conn.cursor()
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    try:
        c.execute('INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                 (username, email, password_hash))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False

def verify_user(username, password):
    """Verify user credentials"""
    conn = sqlite3.connect('users.db', check_same_thread=False)
    c = conn.cursor()
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    c.execute('SELECT * FROM users WHERE username = ? AND password_hash = ?',
             (username, password_hash))
    user = c.fetchone()
    conn.close()
    return user is not None

# -----------------------
# College Site Image Functionality
# -----------------------
COLLEGE_IMAGES_DIR = Path("college_images")
COLLEGE_IMAGES_DIR.mkdir(exist_ok=True)

def get_college_site_image():
    """Get college site image from the college_images folder"""
    try:
        # Look for image files in the college_images folder
        image_extensions = ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp']
        for ext in image_extensions:
            for file_path in COLLEGE_IMAGES_DIR.glob(f"*{ext}"):
                if file_path.exists():
                    with open(file_path, "rb") as img_file:
                        return base64.b64encode(img_file.read()).decode()
        # If no image found, return None
        return None
    except Exception as e:
        print(f"Error loading college image: {e}")
        return None

def get_college_site_response():
    """Get formatted college site information with image for chat"""
    image_base64 = get_college_site_image()
    
    if image_base64:
        # Return a tuple with image HTML and text content separately
        image_html = f"""
<div style="text-align: center; margin: 20px 0;">
    <img src="data:image/png;base64,{image_base64}" style="max-width: 100%; border-radius: 10px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);">
    <p style="color: #666; font-size: 0.9em; margin-top: 8px;">VMKVEC Campus Image</p>
</div>
"""
        has_image = True
    else:
        image_html = """
<div style="text-align: center; margin: 20px 0; padding: 20px; background: #f8f9fa; border-radius: 10px;">
    <p style="color: #666;">No college image available. Please add an image to the college_images folder.</p>
</div>
"""
        has_image = False
    
    contact_info = college_dataset["college_overview"]["contact"]
    
    text_content = f"""
**🌐 Official College Website Information**

**Website:** [{contact_info['website']}]({contact_info['website']})

**📞 Contact Details:**
- **Phone:** {contact_info['phone']}
- **Email:** {contact_info['email']}
- **Address:** {contact_info['address']}

**📍 Campus Location:**
VMKV Engineering College is located in Seeragapadi, Salem - 636 308, Tamil Nadu, India.

**🏫 About VMKVEC:**
Vinayaka Mission's Kirupananda Variyar Engineering College (VMKVEC) is a premier institution established in 1987, offering undergraduate, postgraduate and doctoral programs across various engineering and technology disciplines.

**⭐ Key Features:**
- NAAC 'A' Accredited
- AICTE Approved
- Affiliated to Vinayaka Mission's Research Foundation (Deemed to be University)
- State-of-the-art infrastructure
- Experienced faculty
- Excellent placement record

*For the most current information, events, and updates, please visit our official website.*
"""
    
    return image_html, text_content, has_image

# -----------------------
# Website Scraping Function
# -----------------------
def get_college_website_info():
    """Get latest information from college website"""
    try:
        response = requests.get('https://www.vmkvec.ac.in', timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            website_info = {
                'title': soup.title.string if soup.title else 'VMKVEC - Official Website',
                'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M"),
                'status': 'Live'
            }
            return website_info
    except:
        pass
    return None

# -----------------------
# Enhanced College Datasets with Website Integration
# -----------------------
college_dataset = {
    "college_overview": {
        "title": "Vinayaka Mission's Kirupananda Variyar Engineering College (VMKVEC)",
        "summary": "VMKV Engineering College, established in 1987 in Salem, Tamil Nadu, is a premier institution affiliated with Vinayaka Mission's Research Foundation (Deemed to be University). The college offers undergraduate, postgraduate and doctoral programs across various engineering and technology disciplines. It is NAAC 'A' accredited and approved by AICTE.",
        "history": "Founded in 1987 by the Vinayaka Mission's group to provide quality professional education in Salem region. Over the decades, it has expanded with modern infrastructure, advanced research centers, and experienced faculty members.",
        "vision": "To be a center of excellence in technical education and research, nurturing engineers with ethical values and leadership qualities.",
        "mission": "To provide quality education through innovative teaching methods, research opportunities, and industry collaborations to develop competent professionals.",
        "principal": "Dr. Sasikumar",
        "contact": {
            "phone": "+91-427-2347777, +91-427-2347888",
            "email": "info@vmkvec.ac.in, principal@vmkvec.ac.in",
            "website": "https://www.vmkvec.ac.in",
            "address": "Seeragapadi, Salem - 636 308, Tamil Nadu, India"
        },
        "campus_map_blocks": {
            "Main Block": "Administrative offices, Principal, Admission cell, Accounts department",
            "Engineering Blocks": "Department labs, classrooms, HOD offices, Faculty rooms",
            "Library Block": "Central library with digital resources, reading halls, and research section",
            "Hostel Complex": "Separate hostels for boys and girls with modern amenities",
            "Auditorium": "AC auditorium with 1000+ capacity for events and seminars",
            "Sports Complex": "Playgrounds, indoor stadium, and gymnasium"
        },
        "accreditations": ["NAAC 'A' Grade", "AICTE Approved", "Affiliated to VMRF (Deemed to be University)"],
        "ranking": "Ranked among top engineering colleges in Tamil Nadu by various ranking agencies",
        "official_website": "https://www.vmkvec.ac.in"
    }
}

fees_dataset = {
    "B.Tech Programs": {
        "Biomedical Engineering": {
            "annual_tuition_fee": "₹1,05,000",
            "description": "4-year UG program focusing on medical equipment, healthcare technology, and biomedical instrumentation",
            "additional_fees": "₹15,000 (approx for other charges)",
            "hostel_fees": "₹70,000 - ₹90,000 per year (depending on accommodation type)"
        },
        "Biotechnology": {
            "annual_tuition_fee": "₹1,05,000",
            "description": "4-year UG program focusing on biological processes, genetic engineering, and industrial applications",
            "additional_fees": "₹15,000 (approx for other charges)"
        },
        "Computer Science and Engineering": {
            "annual_tuition_fee": "₹1,10,000",
            "description": "4-year UG program focusing on software development, AI, ML, and computer systems",
            "additional_fees": "₹15,000 (approx for other charges)"
        },
        "Artificial Intelligence and Data Science": {
            "annual_tuition_fee": "₹1,15,000",
            "description": "4-year UG program specializing in AI, machine learning, and data analytics",
            "additional_fees": "₹15,000 (approx for other charges)"
        },
        "Information Technology": {
            "annual_tuition_fee": "₹1,05,000",
            "description": "4-year UG program focusing on IT infrastructure, networking, and software systems",
            "additional_fees": "₹15,000 (approx for other charges)"
        },
        "Civil Engineering": {
            "annual_tuition_fee": "₹95,000",
            "description": "4-year UG program in structural, environmental, and construction engineering",
            "additional_fees": "₹15,000 (approx for other charges)"
        },
        "Electrical and Electronics Engineering": {
            "annual_tuition_fee": "₹1,00,000",
            "description": "4-year UG program in electrical systems, power electronics, and renewable energy",
            "additional_fees": "₹15,000 (approx for other charges)"
        },
        "Electronics and Communication Engineering": {
            "annual_tuition_fee": "₹1,00,000",
            "description": "4-year UG program in electronics, communication systems, and VLSI design",
            "additional_fees": "₹15,000 (approx for other charges)"
        },
        "Mechatronics": {
            "annual_tuition_fee": "₹1,00,000",
            "description": "4-year UG program combining mechanical, electronics, and computer engineering",
            "additional_fees": "₹15,000 (approx for other charges)"
        },
        "Mechanical Engineering": {
            "annual_tuition_fee": "₹95,000",
            "description": "4-year UG program covering design, thermal, and manufacturing engineering",
            "additional_fees": "₹15,000 (approx for other charges)"
        },
        "Pharmaceutical Engineering": {
            "annual_tuition_fee": "₹1,10,000",
            "description": "4-year UG program focusing on drug manufacturing, processes, and pharmaceutical technology",
            "additional_fees": "₹15,000 (approx for other charges)"
        }
    },
    "M.Tech Programs": {
        "Computer Science and Engineering": {
            "annual_tuition_fee": "₹75,000",
            "description": "2-year PG program with specialization in advanced computing",
            "duration": "2 years"
        },
        "Structural Engineering": {
            "annual_tuition_fee": "₹70,000",
            "description": "2-year PG program in structural design and analysis",
            "duration": "2 years"
        },
        "Power Systems Engineering": {
            "annual_tuition_fee": "₹70,000",
            "description": "2-year PG program in electrical power systems and energy management",
            "duration": "2 years"
        },
        "VLSI Design": {
            "annual_tuition_fee": "₹75,000",
            "description": "2-year PG program in Very Large Scale Integration design",
            "duration": "2 years"
        },
        "Manufacturing Engineering": {
            "annual_tuition_fee": "₹70,000",
            "description": "2-year PG program in advanced manufacturing processes",
            "duration": "2 years"
        }
    },
    "MBA Program": {
        "Master of Business Administration": {
            "annual_tuition_fee": "₹80,000",
            "description": "2-year PG program in business management with various specializations",
            "duration": "2 years",
            "specializations": [
                "Marketing Management", "Finance", "Human Resources Management", 
                "Operations Management", "Logistics", "Agri Business Management",
                "Airport & Airlines Management", "Hospital Management", 
                "Real Estate Management", "Healthcare Management", "Entrepreneurship",
                "Business Analytics", "International Business", "Retail Management",
                "Project Management", "Artificial Intelligence", "Cyber Security",
                "Sports Management", "Hotel Management"
            ]
        }
    }
}

faculty_dataset = {
    "total_faculty_count": 185,
    "student_ratio": "1:15",
    "principal": "Dr. Sasikumar",
    "departments": {
        "Biomedical Engineering": {
            "hod": "Dr. D. Vinodkumar",
            "hod_email": "hodbme@vmkvec.edu.in",
            "established": 2004,
            "top_staff": ["Senior Faculty Members", "Clinical Experts"],
            "faculty_count": 18,
            "qualifications": "Ph.D. - 8, M.Tech - 10",
            "specializations": ["Medical Equipment", "Healthcare Technology", "Biomedical Instrumentation", "Clinical Engineering"],
            "vision": "To provide a unique multidisciplinary engineering environment in Biomedical Engineering that focuses on producing graduates who apply scientific knowledge and Engineering design principles to contribute the society by developing Biomedical technology need for national health care system.",
            "mission": "To create an environment in which students thrive to the best in rational design and implementation of medical device and application. To understand local medical problem and developing strategies to tackle these problem to improve human lives. To enhance the challenges of health care problems.",
            "clinical_partners": ["Vinayaka Mission's Kirupananda Variyar Medical College & Hospitals", "Vinayaka Mission Institute of Medical Science", "Annapoorana Medical College & Hospital"]
        },
        "Biotechnology": {
            "hod": "Dr. M. Sridevi",
            "hod_email": "hodbte@vmkvec.edu.in",
            "established": 2005,
            "top_staff": ["Senior Research Faculty", "Lab Specialists"],
            "faculty_count": 16,
            "qualifications": "Ph.D. - 7, M.Tech - 9",
            "specializations": ["Genetic Engineering", "Industrial Biotechnology", "Environmental Biotechnology", "Bioinformatics"],
            "vision": "To apply engineering knowledge through quality education and create novel technologies to address the challenges and needs of the country. To be a Centre of Excellence in the field of Biotechnology equipped to create graduates who endeavour for the welfare of mankind.",
            "mission": "To impart the graduates with theoretical and practical knowledge to apply for multidisciplinary field situation. To enhance the skills of the student for high quality biotechnologies through research. To provide the nation with highly trained professionals who can implement the scientific principles to the continuous improvement of quality and value biotechnological services and products."
        },
        "Computer Science and Engineering": {
            "hod": "Dr. M. Nithya",
            "hod_email": "hodcse@vmkvec.edu.in",
            "established": 1987,
            "top_staff": ["Dr. Senior Faculty", "Prof. Technical Experts"],
            "faculty_count": 28,
            "qualifications": "Ph.D. - 12, M.Tech - 16",
            "specializations": ["AI & ML", "Data Science", "Cyber Security", "Cloud Computing", "Software Engineering"],
            "vision": "To establish a centre of excellence in computer education and research and to create a platform for professionals thereby reaching a pinnacle of glory",
            "mission": "To develop innovative, competent and quality computer engineers by imparting the state-of-the-art technology. To enrich the knowledge of students through value based education. To develop consultancy activities for industrial sectors. To endeavour for constant up gradation of technical expertise of students to cater to the needs of the society."
        },
        "Artificial Intelligence and Data Science": {
            "hod": "Dr. M. Nithya",
            "hod_email": "hodcse@vmkvec.edu.in",
            "established": 2020,
            "top_staff": ["Dr. AI Experts", "Prof. Data Scientists"],
            "faculty_count": 15,
            "qualifications": "Ph.D. - 6, M.Tech - 9",
            "specializations": ["Machine Learning", "Deep Learning", "Big Data Analytics", "Natural Language Processing"]
        },
        "Civil Engineering": {
            "hod": "Mr. R. Santhosh Kumar (Ph.D)",
            "hod_email": "hodcvl@vmkvec.edu.in",
            "established": 2004,
            "top_staff": ["Dr. Structural Experts", "Prof. Environmental Engineers"],
            "faculty_count": 22,
            "qualifications": "Ph.D. - 8, M.Tech - 14",
            "specializations": ["Structural Engineering", "Environmental Engineering", "Construction Management", "Transportation Engineering"],
            "vision": "To achieve excellence in the field of Technical Education, eventually contributing to our National Development.",
            "mission": "To impart engineering knowledge through innovative, creative and entrepreneurial approaches. To develop skill sets among the students so as to make them globally competitive. To inculcate value system among the students there by making them, follow ethical values in life and later in their profession."
        },
        "Electrical and Electronics Engineering": {
            "hod": "Dr. P. Selvam",
            "hod_email": "hodeee@vmkvec.edu.in",
            "established": 1995,
            "top_staff": ["Dr. R. Devarajan", "Senior Power Engineers"],
            "faculty_count": 20,
            "qualifications": "Ph.D. - 9, M.Tech - 11",
            "specializations": ["Power Systems", "Renewable Energy", "Control Systems", "Power Electronics"],
            "vision": "To provide high quality education and make the students world class engineer in electrical and electronics to face the challenges at the national level and global level.",
            "mission": "To equip the students with the knowledge and skills needed for high quality engineering work as well as electrical engineering and research in renewable energy, advanced power system, generation and distribution and to equip its graduates with a broad intellectual spectrum in order to prepare them for diverse and competitive career paths."
        },
        "Electronics and Communication Engineering": {
            "hod": "Dr. T. Muthumanickam",
            "hod_email": "hodece@vmkvec.edu.in",
            "established": 1987,
            "top_staff": ["VLSI Experts", "Communication Engineers"],
            "faculty_count": 25,
            "qualifications": "Ph.D. - 11, M.Tech - 14",
            "specializations": ["VLSI Design", "Embedded Systems", "Communication Networks", "Signal Processing"],
            "vision": "To attain and ensure International acclaim & excellence on par with the global standards in the spheres of Education, Research & Technology.",
            "mission": "To continue to be a fore-runner in uplifting the rural and backward sections of the Nation, contributing significantly for the welfare of mankind through Education, Research & Technology."
        },
        "Management - MBA": {
            "hod": "Dr. B. Rajnarayanan",
            "hod_email": "hodmba@vmkvec.edu.in",
            "established": 2005,
            "top_staff": ["Marketing Experts", "Finance Professionals", "HR Specialists"],
            "faculty_count": 15,
            "qualifications": "Ph.D. - 8, MBA - 7",
            "specializations": ["Marketing", "Finance", "Human Resources", "Operations", "Business Analytics", "International Business"],
            "vision": "To offer innovative programme in Management aspects at various levels to impart, nurture, and harness the managerial, innovative and entrepreneurial skill of the incumbents to provide the country with the best pool of talents to enable the society to achieve the objectives of sustainable development.",
            "mission": "To prepare and provide the incumbents with analytical, reasoning, logical decision making and vocational skills in the field of business and management. To focus their skill towards a broad spectrum of diverse and competitive skills. To enable them to manage unknown future and to attain sustainable growth."
        },
        "Mechanical Engineering": {
            "hod": "Prof. N. Rajan",
            "hod_email": "hodmech@vmkvec.edu.in",
            "established": 1987,
            "top_staff": ["Automotive Experts", "Thermal Engineers", "Design Specialists"],
            "faculty_count": 24,
            "qualifications": "Ph.D. - 10, M.Tech - 14",
            "specializations": ["Automotive Engineering", "Aeronautical Engineering", "Energy Engineering", "Manufacturing"],
            "vision": "To attain and ensure International acclaim & excellence on par with the need of the hour in all spheres of Education, Research & Technology.",
            "mission": "To continue to be a front-runner in uplifting the rural and backward sections of the Nation & the World, contributing significantly for the welfare of mankind through Education, Research & Technology."
        },
        "Pharmaceutical Engineering": {
            "hod": "Dr. S. Anusuya",
            "hod_email": "hodpce@vmkvec.edu.in",
            "established": 2018,
            "top_staff": ["Pharmaceutical Experts", "Drug Development Specialists"],
            "faculty_count": 12,
            "qualifications": "Ph.D. - 6, M.Tech - 6",
            "specializations": ["Drug Manufacturing", "Pharmaceutical Processes", "Quality Control", "Drug Design"],
            "vision": "To provide quality education, foster research and development in Pharmaceutical Engineering, evolve innovative solutions for industrial problems and serve for humanity, upraise the department to reach the apex of glory in pharmaceutical education and research.",
            "mission": "Deeply inoculate the treasure of pharmaceutical education and research into the inquisitorial minds of students through practicing with state of the art infrastructural facilities to instigate the multi-disciplinary expertise to meet the needs of pharmaceutical and allied industries."
        },
        "Science and Humanities": {
            "mathematics_hod": "Dr. P. Sasikala",
            "physics_hod": "Dr. C. Senthil Kumar",
            "chemistry_hod": "Dr. A.R. Sasieekhumar",
            "english_hod": "Dr. P. Saradha",
            "hod_emails": {
                "mathematics": "hodmaths@vmkvec.edu.in",
                "physics": "hodphysics@vmkvec.edu.in",
                "chemistry": "hodchemistry@vmkvec.edu.in",
                "english": "hodenglish@vmkvec.edu.in"
            },
            "established": 1987,
            "faculty_count": 35,
            "qualifications": "Ph.D. - 20, M.Phil - 10, M.Sc - 5",
            "specializations": ["Mathematics", "Physics", "Chemistry", "English", "Communication Skills"]
        }
    }
}

facilities_dataset = {
    "library": {
        "name": "Annapoorna Central Library",
        "description": "Spacious central library with over 60,000 volumes, 150+ print journals, and access to numerous e-resources including IEEE, Springer, and Elsevier databases. Digital library section with computer terminals. Spread over 12,000 sqft with air-conditioned facilities.",
        "location": "Library Block, near Main Block",
        "timings": "8:00 AM - 8:00 PM (Monday to Saturday), 10:00 AM - 4:00 PM (Sunday)",
        "special_features": ["Digital Library", "Reference Section", "Periodical Section", "Book Bank", "E-Learning Centre", "Virtual Lab", "NPTEL Resources"],
        "resources": {
            "books": "55,143 volumes across 16,432 titles",
            "e_journals": "235+ including DELNET and PROQUEST",
            "theses": "344",
            "project_reports": "3,118",
            "e_books": "3,633",
            "seating_capacity": "300 students"
        },
        "services": ["Book Circulation", "OPAC", "Reprographic", "Internet Access", "Career Guidance", "Question Bank", "Digital Resources"]
    },
    "sports": {
        "description": "Comprehensive sports facilities including cricket ground, football field, basketball court, volleyball court, badminton courts, indoor stadium with table tennis, chess, and carrom facilities. Well-equipped gymnasium.",
        "location": "Sports Complex at campus rear",
        "coaching": "Available for various sports",
        "achievements": "University level champions in cricket and athletics",
        "vision": "All Students will be physically educated, having acquired motor skills to perform a variety of physical activities, physical fitness knowledge and motivation to pursue a healthy and active lifestyle.",
        "contact": "dpe@vmkvec.edu.in"
    },
    "labs": {
        "description": "State-of-the-art laboratories for all departments with modern equipment and technology. All systems are well connected with Network and UPS systems. Includes specialized labs for each engineering discipline with latest equipment.",
        "location": "Various Engineering Blocks",
        "special_labs": [
            "Advanced Computing Lab", "VLSI Design Lab", "CAD/CAM Lab", 
            "Thermal Engineering Lab", "Structural Testing Lab", 
            "Biomedical Equipment Lab", "Pharmaceutical Research Lab",
            "Biotechnology Research Lab", "Electronics Communication Lab"
        ],
        "features": ["NPTEL E-Learning", "Virtual Lab", "Wi-Fi Enabled", "1GBPS Internet"]
    },
    "hostel": {
        "description": "Separate hostels for boys and girls with modern amenities including Wi-Fi, reading rooms, recreation rooms, and hygienic dining facilities. 24/7 security and medical assistance. Newly built in-campus hostels with healthy atmosphere.",
        "location": "Hostel Complex in campus",
        "capacity": "Boys - 500 students, Girls - 250 students",
        "rooms": "Single, Double, and Triple occupancy options available",
        "facilities": [
            "Sports facilities", "Separate mess", "Hygienic food", 
            "Medical services", "Recreation facilities", "Telephone facilities",
            "Purified water", "24/7 security"
        ]
    },
    "transport": {
        "description": "College buses covering all major routes in and around Salem city for students and staff convenience.",
        "routes": "Covering major areas of Salem and nearby towns",
        "fee": "As per distance (₹5,000 - ₹15,000 per year approx)"
    },
    "cafeteria": {
        "description": "Spacious and hygienic cafeteria serving nutritious and affordable food items. Separate vegetarian and non-vegetarian sections.",
        "location": "Central location near main block",
        "timings": "8:00 AM - 6:00 PM"
    },
    "wi_fi": {
        "description": "Campus-wide Wi-Fi connectivity with 1GBPS bandwidth from NKN-NMEICT and BSNL. Wireless networking available anywhere in the campus.",
        "coverage": "Entire campus including classrooms, library, and hostels",
        "bandwidth": "1GBPS",
        "providers": ["NKN-NMEICT", "BSNL"]
    }
}

placement_dataset = {
    "overview": {
        "placement_rate": "85%",
        "highest_package": "₹18 LPA",
        "average_package": "₹4.5 LPA",
        "recruiting_companies": "100+"
    },
    "top_recruiters": [
        "TCS", "Infosys", "Wipro", "Cognizant", "Accenture",
        "IBM", "Amazon", "Zoho", "HCL", "Tech Mahindra",
        "L&T", "Ashok Leyland", "Caterpillar", "Samsung",
        "Biocon", "Apollo Hospitals", "Fortis Healthcare"
    ],
    "department_wise_placements": {
        "Computer Science and Engineering": {
            "placement_rate": "92%",
            "average_package": "₹5.2 LPA"
        },
        "Artificial Intelligence and Data Science": {
            "placement_rate": "88%",
            "average_package": "₹5.5 LPA"
        },
        "Biomedical Engineering": {
            "placement_rate": "80%",
            "average_package": "₹4.0 LPA",
            "recruiters": ["Medical Equipment Companies", "Hospitals", "Pharmaceutical Companies", "Healthcare Organizations"]
        },
        "Biotechnology": {
            "placement_rate": "78%",
            "average_package": "₹3.8 LPA",
            "recruiters": ["Biotech Companies", "Research Institutions", "Pharmaceutical Companies"]
        },
        "Electronics and Communication Engineering": {
            "placement_rate": "82%",
            "average_package": "₹4.2 LPA"
        },
        "Electrical and Electronics Engineering": {
            "placement_rate": "80%",
            "average_package": "₹4.0 LPA"
        },
        "Mechanical Engineering": {
            "placement_rate": "78%",
            "average_package": "₹3.8 LPA"
        },
        "Civil Engineering": {
            "placement_rate": "75%",
            "average_package": "₹3.5 LPA"
        },
        "Pharmaceutical Engineering": {
            "placement_rate": "82%",
            "average_package": "₹4.2 LPA",
            "recruiters": ["Pharmaceutical Companies", "Drug Manufacturing Units", "Research Centers"]
        }
    },
    "training_programs": [
        "Aptitude training",
        "Technical skills development",
        "Communication skills",
        "Group discussion practice",
        "Mock interviews",
        "Soft skills training"
    ]
}

combined_dataset = {
    "college": college_dataset,
    "fees": fees_dataset,
    "faculty": faculty_dataset,
    "facilities": facilities_dataset,
    "placement": placement_dataset
}

# -----------------------
# Translation System
# -----------------------
translations = {
    "en": {
        "welcome": "🤖 Welcome to VMKVEC AI Assistant!",
        "subtitle": "Your Intelligent College Information Guide",
        "quick_actions": "🚀 Quick Actions",
        "departments": "Tell me about Computer Science department",
        "fees": "What are the B.Tech fees?",
        "placements": "Show placement statistics",
        "facilities": "List college facilities",
        "hods": "Who are the HODs?",
        "contact": "Contact information",
        "college_site": "College Site Information",
        "voice_input": "🎤 Voice Input",
        "english": "🎤 English",
        "tamil": "🎤 Tamil",
        "voice_tip": "💡 Click button and speak clearly into microphone",
        "type_message": "💬 Type Your Message",
        "placeholder": "Type your question here...",
        "send": "🚀 Send Message",
        "save": "💾 Save Chat",
        "new_chat": "🆕 New Chat",
        "chat_history": "💬 Chat History",
        "delete_all": "🗑 Delete All",
        "college_site_btn": "🏫 College Site",
        "recent_chats": "Recent Chats:",
        "logout": "🚪 Logout",
        "settings": "⚙ Settings",
        "language": "🌐 Language",
        "select_language": "Select Language:",
        "groq_api": "🔑 Groq API Key",
        "groq_placeholder": "gsk_...",
        "groq_help": "Get free API key: https://console.groq.com",
        "groq_active": "✅ Groq AI Active",
        "fallback_mode": "ℹ Fallback Mode",
        "voice_settings": "🔊 Voice Settings",
        "auto_voice": "Auto Voice Response",
        "auto_help": "Automatically speak AI responses when enabled",
        "profile": "👤 Profile",
        "contact_us": "📞 Contact Us",
        "today": "Today",
        "yesterday": "Yesterday",
        "days_ago": "Days ago",
        "listening": "🔴 Listening... Speak now!",
        "processing": "🔄 Processing speech...",
        "no_speech": "⏱ No speech detected. Please try again.",
        "not_understand": "❌ Could not understand audio. Please speak clearly.",
        "recognition_error": "❌ Speech recognition error",
        "captured": "✅ Captured",
        "thinking": "🤔 Thinking...",
        "saved": "✅ Saved!",
        "all_deleted": "✅ All history deleted!",
        "ready_listen": "🎤 Ready to listen",
        "you": "You",
        "about_chatbot": "🤖 About VMKVEC AI Assistant",
        "features": "✨ Features",
        "how_to_use": "📖 How to Use",
        "chatbot_info": "VMKVEC AI Assistant is your intelligent college information guide that provides comprehensive information about Vinayaka Mission's Kirupananda Variyar Engineering College.",
        "feature_list": """• Department Information (CSE, AI&DS, ECE, Mechanical, Civil)
• Fee Structure for all programs
• Faculty Details and HOD Information
• College Facilities and Infrastructure
• Placement Statistics and Top Recruiters
• Contact Information
• Voice Input Support (English & Tamil)
• Multi-language Support""",
        "usage_guide": """1. Use Quick Actions for common questions
2. Type your question in the text input
3. Use voice input for hands-free interaction
4. Switch between English and Tamil languages
5. Enable auto voice for audio responses
6. Save important conversations""",
        "save_settings": "💾 Save Settings",
        "mic_button": "🎤",
        "voice_input_settings": "Voice Input Settings",
        "enable_voice": "Enable Voice Input",
        "voice_language": "Voice Input Language",
        "api_key_status": "API Key Status",
        "api_verified": "✅ API Key Verified and Working",
        "api_invalid": "❌ Invalid API Key",
        "api_missing": "⚠ No API Key Provided",
        "test_api": "Test API Key",
        "enter_api_key": "Enter Groq API Key",
        "available_models": "Available Models",
        "select_model": "Select AI Model"
    },
    "ta": {
        "welcome": "🤖 VMKVEC AI உதவியாளருக்கு வரவேற்கிறோம்!",
        "subtitle": "உங்கள் புத்திசாலி கல்லூரி தகவல் வழிகாட்டி",
        "quick_actions": "🚀 விரைவு செயல்கள்",
        "departments": "கணினி அறிவியல் துறை பற்றி",
        "fees": "பி.டெக் கட்டணம் என்ன?",
        "placements": "வேலைவாய்ப்பு புள்ளிவிவரம்",
        "facilities": "கல்லூரி வசதிகள்",
        "hods": "துறை தலைவர்கள் யார்?",
        "contact": "தொடர்பு தகவல்",
        "college_site": "கல்லூரி தள தகவல்",
        "voice_input": "🎤 குரல் உள்ளீடு",
        "english": "🎤 ஆங்கிலம்",
        "tamil": "🎤 தமிழ்",
        "voice_tip": "💡 பொத்தானை கிளிக் செய்து தெளிவாக பேசுங்கள்",
        "type_message": "💬 உங்கள் செய்தியை தட்டச்சு செய்யுங்கள்",
        "placeholder": "உங்கள் கேள்வியை இங்கே தட்டச்சு செய்யுங்கள்...",
        "send": "🚀 செய்தியை அனுப்புங்கள்",
        "save": "💾 உரையாடலை சேமிக்கவும்",
        "new_chat": "🆕 புதிய உரையாடல்",
        "chat_history": "💬 உரையாடல் வரலாறு",
        "delete_all": "🗑 அனைத்தையும் நீக்கு",
        "college_site_btn": "🏫 கல்லூரி தளம்",
        "recent_chats": "சமீபத்திய உரையாடல்கள்:",
        "logout": "🚪 வெளியேறு",
        "settings": "⚙ அமைப்புகள்",
        "language": "🌐 மொழி",
        "select_language": "மொழியை தேர்ந்தெடுக்கவும்:",
        "groq_api": "🔑 Groq API விசை",
        "groq_placeholder": "gsk_...",
        "groq_help": "இலவச API விசை பெற: https://console.groq.com",
        "groq_active": "✅ Groq AI செயலில்",
        "fallback_mode": "ℹ பின்னிடு முறை",
        "voice_settings": "🔊 குரல் அமைப்புகள்",
        "auto_voice": "தானியங்கி குரல் பதில்",
        "auto_help": "இயக்கப்பட்டால் தானாக AI பதில்களை பேசும்",
        "profile": "👤 சுயவிவரம்",
        "contact_us": "📞 எங்களை தொடர்பு கொள்ளுங்கள்",
        "today": "இன்று",
        "yesterday": "நேற்று",
        "days_ago": "நாட்களுக்கு முன்பு",
        "listening": "🔴 கேட்கிறது... இப்போது பேசுங்கள்!",
        "processing": "🔄 பேச்சு செயலாக்கப்படுகிறது...",
        "no_speech": "⏱ பேச்சு கண்டறியப்படவில்லை. தயவு செய்து மீண்டும் முயறிக்கவும்.",
        "not_understand": "❌ ஆடியோவை புரிந்து கொள்ள முடியவில்லை. தயவு செய்து தெளிவாக பேசுங்கள்.",
        "recognition_error": "❌ பேச்சு அங்கீகார பிழை",
        "captured": "✅ பதிவானது",
        "thinking": "🤔 யோசிக்கிறது...",
        "saved": "✅ சேமிக்கப்பட்டது!",
        "all_deleted": "✅ அனைத்து வரலாறும் நீக்கப்பட்டது!",
        "ready_listen": "🎤 கேட்க தயாராக உள்ளது",
        "you": "நீங்கள்",
        "about_chatbot": "🤖 VMKVEC AI உதவியாளர் பற்றி",
        "features": "✨ அம்சங்கள்",
        "how_to_use": "📖 பயன்படுத்தும் முறை",
        "chatbot_info": "VMKVEC AI உதவியாளர் உங்கள் புத்திசாலி கல்லூரி தகவல் வழிகாட்டியாகும், இது விநாயகா மிஷனின் கிருபானந்த வாரியார் பொறியியல் கல்லூரி பற்றிய விரிவான தகவல்களை வழங்குகிறது.",
        "feature_list": """• துறை தகவல்கள் (CSE, AI&DS, ECE, மெக்கானிக்கல், சிவில்)
• அனைத்து நிரல்களுக்கான கட்டண அமைப்பு
• ஆசிரியர் விவரங்கள் மற்றும் துறைத் தலைவர் தகவல்கள்
• கல்லூரி வசதிகள் மற்றும் உள்கட்டமைப்பு
• வேலைவாய்ப்பு புள்ளிவிவரங்கள் மற்றும் முதன்மை நிறுவனங்கள்
• தொடர்பு தகவல்கள்
• குரல் உள்ளீடு ஆதரவு (ஆங்கிலம் & தமிழ்)
• பல மொழி ஆதரவு""",
        "usage_guide": """1. பொதுவான கேள்விகளுக்கு விரைவு செயல்களைப் பயன்படுத்தவும்
2. உரை உள்ளீட்டில் உங்கள் கேள்வியை தட்டச்சு செய்யவும்
3. கைகளில்லா தொடர்புக்கு குரல் உள்ளீட்டைப் பயன்படுத்தவும்
4. ஆங்கிலம் மற்றும் தமிழ் மொழிகளுக்கு இடையே மாறவும்
5. ஆடியோ பதில்களுக்கு தானியங்கி குரலை இயக்கவும்
6. முக்கியமான உரையாடல்களை சேமிக்கவும்""",
        "save_settings": "💾 அமைப்புகளை சேமிக்கவும்",
        "mic_button": "🎤",
        "voice_input_settings": "Voice Input Settings",
        "enable_voice": "Enable Voice Input",
        "voice_language": "Voice Input Language",
        "api_key_status": "API Key Status",
        "api_verified": "✅ API Key Verified and Working",
        "api_invalid": "❌ Invalid API Key",
        "api_missing": "⚠ No API Key Provided",
        "test_api": "Test API Key",
        "enter_api_key": "Enter Groq API Key",
        "available_models": "Available Models",
        "select_model": "Select AI Model"
    }
}

def get_text(key):
    """Get translated text based on current language"""
    lang = st.session_state.get("language", "en")
    return translations[lang].get(key, key)

# -----------------------
# Available Groq Models (Updated)
# -----------------------
AVAILABLE_MODELS = [
    "llama-3.1-8b-instant",
    "llama-3.1-70b-versatile", 
    "mixtral-8x7b-32768",
    "gemma2-9b-it"
]

DEFAULT_MODEL = "llama-3.1-8b-instant"

# -----------------------
# Enhanced Logo Functions with Image Support
# -----------------------
def get_base64_logo():
    """Convert logo to base64 for embedding"""
    try:
        logo_path = "static/logo.png"
        if os.path.exists(logo_path):
            with open(logo_path, "rb") as img_file:
                return base64.b64encode(img_file.read()).decode()
    except Exception:
        pass
    return None

def get_college_logo():
    """Display college logo with image"""
    logo_base64 = get_base64_logo()
    
    if logo_base64:
        return f"""
        <div style="text-align: center; background: white; padding: 15px; border-radius: 15px; margin: 10px 0; box-shadow: 0 8px 25px rgba(0,0,0,0.1);">
            <img src="data:image/png;base64,{logo_base64}" style="max-width: 180px; margin-bottom: 10px;">
            <h2 style="color: #5C352C; margin: 8px 0; font-size: 1.7em; font-weight: bold;">
                VMKVEC AI Assistant
            </h2>
            <p style="color: #333333; margin: 3px 0; font-size: 1em; font-weight: 500;">
                {get_text('subtitle')}
            </p>
            <div style="height: 2px; background: linear-gradient(90deg, #5C352C, #956959); margin: 8px 50px;"></div>
            <p style="color: #666; margin: 3px 0; font-size: 0.85em;">
                Vinayaka Mission's Kirupananda Variyar Engineering College
            </p>
        </div>
        """
    else:
        return f"""
        <div style="text-align: center; background: linear-gradient(135deg, #E9B48A, #956959); 
                    padding: 20px; border-radius: 15px; color: white; margin: 10px 0; box-shadow: 0 10px 30px rgba(0,0,0,0.3);">
            <h1 style="margin: 0; font-size: 2em; font-weight: bold;">
                VINAYAKA MISSION'S
            </h1>
            <h2 style="margin: 8px 0; font-size: 1.6em; font-weight: bold;">
                KRUPANANDA VARIYAR
            </h2>
            <h3 style="margin: 0; font-size: 1.3em; font-weight: bold;">
                ENGINEERING COLLEGE
            </h3>
            <div style="height: 2px; background: white; margin: 12px 60px;"></div>
            <p style="margin: 8px 0 0 0; font-size: 1em; opacity: 0.9;">
                AI Assistant | Salem, Tamil Nadu
            </p>
        </div>
        """

def get_college_logo_small():
    """Small logo for sidebar"""
    logo_base64 = get_base64_logo()
    
    if logo_base64:
        return f"""
        <div style="text-align: center; background: rgba(255,255,255,0.1); padding: 12px; border-radius: 10px; margin: 8px 0;">
            <img src="data:image/png;base64,{logo_base64}" style="max-width: 70px; margin-bottom: 6px;">
            <h4 style="color: white; margin: 3px 0; font-size: 0.85em; font-weight: bold;">
                VMKVEC AI
            </h4>
            <p style="color: rgba(255,255,255,0.8); margin: 0; font-size: 0.65em;">
                {get_text('subtitle')}
            </p>
        </div>
        """
    else:
        return """
        <div style="text-align: center; background: rgba(255,255,255,0.1); padding: 12px; border-radius: 10px; margin: 8px 0;">
            <h4 style="color: white; margin: 0; font-size: 0.9em; font-weight: bold;">
                VMKVEC
            </h4>
            <p style="color: rgba(255,255,255,0.8); margin: 2px 0; font-size: 0.75em;">
                AI Assistant
            </p>
        </div>
        """

def get_college_logo_footer():
    """Small logo for footer section"""
    logo_base64 = get_base64_logo()
    
    if logo_base64:
        return f"""
        <div style="text-align: center; background: rgba(255,255,255,0.1); padding: 10px; border-radius: 10px; margin: 20px 0;">
            <img src="data:image/png;base64,{logo_base64}" style="max-width: 50px; margin-bottom: 5px;">
            <p style="color: #666; margin: 0; font-size: 0.8em;">
                VMKVEC AI Assistant © 2024
            </p>
        </div>
        """
    else:
        return """
        <div style="text-align: center; color: #666; font-size: 0.8em; margin: 20px 0;">
            VMKVEC AI Assistant © 2024
        </div>
        """

def get_auth_logo():
    """Enhanced logo for authentication pages (login/signup)"""
    logo_base64 = get_base64_logo()
    
    if logo_base64:
        return f"""
        <div style="text-align: center; padding: 20px 0 10px 0; margin-bottom: 20px;">
            <img src="data:image/png;base64,{logo_base64}" style="max-width: 150px; margin-bottom: 15px; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
            <h1 style="color: #5C352C; margin: 5px 0; font-size: 2em; font-weight: bold;">
                VMKVEC AI Assistant
            </h1>
            <p style="color: #666; margin: 0; font-size: 1.1em; font-weight: 500;">
                Your Intelligent College Information Guide
            </p>
            <div style="height: 3px; background: linear-gradient(90deg, #5C352C, #956959); margin: 15px 60px; border-radius: 2px;"></div>
            <p style="color: #888; margin: 8px 0 0 0; font-size: 0.9em;">
                Vinayaka Mission's Kirupananda Variyar Engineering College
            </p>
        </div>
        """
    else:
        return """
        <div style="text-align: center; background: linear-gradient(135deg, #E9B48A, #956959); 
                    padding: 30px; border-radius: 20px; color: white; margin: 0 0 30px 0; box-shadow: 0 10px 30px rgba(0,0,0,0.2);">
            <h1 style="margin: 0; font-size: 2.4em; font-weight: bold; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
                VINAYAKA MISSION'S
            </h1>
            <h2 style="margin: 10px 0; font-size: 2em; font-weight: bold; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
                KRUPANANDA VARIYAR
            </h2>
            <h3 style="margin: 0; font-size: 1.6em; font-weight: bold; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
                ENGINEERING COLLEGE
            </h3>
            <div style="height: 3px; background: white; margin: 15px 100px; border-radius: 2px;"></div>
            <p style="margin: 12px 0 0 0; font-size: 1.2em; opacity: 0.9; font-weight: 500;">
                AI Assistant | Intelligent College Information Guide
            </p>
        </div>
        """

# -----------------------
# Enhanced Premium CSS Styles with Complete Text Visibility Fix
# -----------------------
def premium_css():
    st.markdown("""
    <style>
    :root {
        --primary-color: #E9B48A;
        --secondary-color: #956959;
        --tertiary-color: #5C352C;
        --dark-color: #2A1713;
        --background-color: #F5F1ED;
        --text-color: #333333;
        --accent-color: #D4A373;
    }
    
    .stApp {
        background-color: var(--background-color);
        color: var(--text-color);
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(135deg, var(--tertiary-color), var(--dark-color));
        color: white;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
        color: var(--dark-color);
        border: none;
        border-radius: 8px;
        padding: 8px 15px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(149,105,89,0.3);
        background: linear-gradient(135deg, var(--secondary-color), var(--tertiary-color));
        color: white;
    }
    
    .chat-message {
        padding: 15px;
        border-radius: 12px;
        margin: 10px 0;
        line-height: 1.5;
    }
    
    .chat-user {
        background: rgba(233,180,138,0.15);
        border: 1px solid rgba(233,180,138,0.3);
        border-left: 4px solid var(--primary-color);
    }
    
    .chat-bot {
        background: white;
        border: 1px solid rgba(0,0,0,0.1);
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        border-left: 4px solid var(--secondary-color);
    }
    
    .main-container {
        max-width: 900px;
        margin: 0 auto;
        padding: 20px;
    }
    
    .welcome-message {
        text-align: center;
        padding: 30px;
        background: white;
        border-radius: 15px;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        margin: 20px 0;
        border-left: 6px solid var(--primary-color);
    }
    
    .quick-actions {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border-left: 6px solid var(--secondary-color);
    }
    
    .voice-buttons-container {
        display: flex;
        justify-content: space-around;
        align-items: center;
        background: white;
        padding: 15px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        border-left: 4px solid var(--primary-color);
    }
    
    .recording-indicator {
        text-align: center;
        padding: 10px;
        background: rgba(255,0,0,0.1);
        border-radius: 8px;
        margin: 10px 0;
        color: #FF0000;
        font-weight: bold;
        border-left: 4px solid #FF0000;
    }
    
    .profile-actions {
        background: rgba(255,255,255,0.15);
        padding: 10px;
        border-radius: 10px;
        margin: 10px 0;
        border-left: 4px solid var(--primary-color);
    }
    
    .api-status-verified {
        background: rgba(0,255,0,0.1);
        padding: 10px;
        border-radius: 8px;
        color: green;
        border-left: 4px solid green;
    }
    
    .api-status-missing {
        background: rgba(255,165,0,0.1);
        padding: 10px;
        border-radius: 8px;
        color: orange;
        border-left: 4px solid orange;
    }
    
    header[data-testid="stHeader"] {
        background-color: var(--tertiary-color) !important;
    }
    
    [data-testid="collapsedControl"] {
        background-color: var(--tertiary-color);
    }
    
    .settings-container {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin: 10px 0;
        border-left: 6px solid var(--primary-color);
    }
    
    .contact-container {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin: 10px 0;
        border-left: 6px solid var(--secondary-color);
    }
    
    .about-container {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin: 10px 0;
        border-left: 6px solid var(--tertiary-color);
    }
    
    /* Enhanced Input Field Styling */
    .stTextInput > div > div > input {
        border: 2px solid var(--primary-color) !important;
        border-radius: 10px !important;
        padding: 12px 15px !important;
        font-size: 16px !important;
        background: white !important;
        color: var(--text-color) !important;
        transition: all 0.3s ease !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: var(--secondary-color) !important;
        box-shadow: 0 0 0 3px rgba(149,105,89,0.2) !important;
        background: #FFF9F5 !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #999 !important;
        font-size: 14px !important;
    }
    
    /* Label Styling */
    .stTextInput label {
        color: var(--tertiary-color) !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        margin-bottom: 8px !important;
    }
    
    .stSelectbox > div > div {
        border: 1px solid var(--primary-color);
        border-radius: 8px;
    }
    
    .stRadio > div {
        border: 1px solid var(--primary-color);
        border-radius: 8px;
        padding: 10px;
    }
    
    /* Enhanced Auth Container */
    .auth-container {
        max-width: 450px;
        margin: 20px auto;
        padding: 40px 35px;
        background: white;
        border-radius: 20px;
        box-shadow: 0 15px 40px rgba(0,0,0,0.12);
        border: 1px solid rgba(233,180,138,0.3);
    }
    
    /* Auth Button Styling */
    .auth-button {
        width: 100%;
        padding: 14px;
        background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: bold;
        font-size: 16px;
        margin: 20px 0 10px 0;
        transition: all 0.3s ease;
    }
    
    .auth-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(149,105,89,0.4);
        background: linear-gradient(135deg, var(--secondary-color), var(--tertiary-color));
    }
    
    /* Secondary Auth Button */
    .auth-secondary {
        width: 100%;
        padding: 12px;
        background: transparent;
        color: var(--secondary-color);
        border: 2px solid var(--secondary-color);
        border-radius: 10px;
        font-weight: bold;
        font-size: 14px;
        margin: 10px 0;
        transition: all 0.3s ease;
    }
    
    .auth-secondary:hover {
        background: var(--secondary-color);
        color: white;
        transform: translateY(-1px);
    }
    
    /* Auth Title */
    .auth-title {
        text-align: center;
        color: var(--tertiary-color);
        margin-bottom: 30px;
        font-size: 1.8em;
        font-weight: bold;
    }
    
    /* Input Container */
    .input-container {
        margin-bottom: 20px;
    }
    
    /* Error Message Styling */
    .stAlert {
        border-radius: 10px;
        padding: 15px;
    }
    
    /* Success Message Styling */
    .stSuccess {
        border-radius: 10px;
        padding: 15px;
    }
    
    /* COMPLETE FIX: Settings Page Text Visibility */
    /* Main headings */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: var(--tertiary-color) !important;
        font-weight: bold !important;
    }
    
    .stMarkdown h1 {
        font-size: 2em !important;
        margin-top: 20px !important;
        margin-bottom: 20px !important;
    }
    
    .stMarkdown h2 {
        font-size: 1.5em !important;
        margin-top: 25px !important;
        margin-bottom: 15px !important;
        border-bottom: 2px solid var(--primary-color);
        padding-bottom: 8px;
    }
    
    .stMarkdown h3 {
        font-size: 1.2em !important;
        margin-top: 20px !important;
        margin-bottom: 10px !important;
        color: var(--secondary-color) !important;
    }
    
    /* Paragraph text */
    .stMarkdown p {
        color: var(--text-color) !important;
        font-size: 14px !important;
        line-height: 1.5 !important;
    }
    
    /* Radio button labels - COMPLETE FIX */
    .stRadio > label {
        color: var(--text-color) !important;
        font-weight: 500 !important;
        font-size: 14px !important;
    }
    
    .stRadio > div {
        background: white !important;
        border: 2px solid var(--primary-color) !important;
        border-radius: 10px !important;
        padding: 15px !important;
        margin: 8px 0 !important;
    }
    
    .stRadio > div:hover {
        background: #FFF9F5 !important;
        border-color: var(--secondary-color) !important;
    }
    
    /* Radio button individual options */
    .stRadio [data-testid="stMarkdownContainer"] p {
        color: var(--text-color) !important;
        font-weight: 500 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    
    /* Checkbox labels */
    .stCheckbox > label {
        color: var(--text-color) !important;
        font-weight: 500 !important;
        font-size: 14px !important;
    }
    
    .stCheckbox > div {
        background: white !important;
        border: 2px solid var(--primary-color) !important;
        border-radius: 8px !important;
        padding: 10px 15px !important;
        margin: 8px 0 !important;
    }
    
    /* Selectbox labels */
    .stSelectbox > label {
        color: var(--tertiary-color) !important;
        font-weight: 600 !important;
        font-size: 14px !important;
    }
    
    /* Help text */
    .stTooltipIcon, .stHelp {
        color: var(--secondary-color) !important;
    }
    
    /* Settings specific styling */
    .settings-section {
        background: white;
        padding: 25px;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin: 15px 0;
        border-left: 6px solid var(--primary-color);
    }
    
    .settings-title {
        color: var(--tertiary-color) !important;
        font-size: 1.8em !important;
        font-weight: bold !important;
        margin-bottom: 25px !important;
        text-align: center;
        border-bottom: 3px solid var(--primary-color);
        padding-bottom: 15px;
    }
    
    .settings-subtitle {
        color: var(--secondary-color) !important;
        font-size: 1.3em !important;
        font-weight: 600 !important;
        margin-top: 25px !important;
        margin-bottom: 15px !important;
        padding-left: 10px;
        border-left: 4px solid var(--accent-color);
    }
    
    .settings-help-text {
        color: #666 !important;
        font-size: 0.9em !important;
        font-style: italic !important;
        margin-top: 5px !important;
        margin-bottom: 15px !important;
        padding-left: 15px;
        border-left: 2px solid #ddd;
    }
    
    /* Ensure all Streamlit widget text is visible */
    div[data-testid="stVerticalBlock"] > div > div {
        color: var(--text-color) !important;
    }
    
    /* Fix for radio button text inside the widget */
    .st-bd, .st-be, .st-bf, .st-bg, .st-bh, .st-bi, .st-bj, .st-bk, .st-bl, .st-bm, .st-bn, .st-bo, .st-bp, .st-bq, .st-br, .st-bs, .st-bt, .st-bu, .st-bv, .st-bw, .st-bx, .st-by, .st-bz, .st-c0, .st-c1, .st-c2, .st-c3, .st-c4, .st-c5, .st-c6, .st-c7, .st-c8, .st-c9, .st-ca, .st-cb, .st-cc, .st-cd, .st-ce, .st-cf, .st-cg, .st-ch, .st-ci, .st-cj, .st-ck, .st-cl, .st-cm, .st-cn, .st-co, .st-cp, .st-cq, .st-cr, .st-cs, .st-ct, .st-cu, .st-cv, .st-cw, .st-cx, .st-cy, .st-cz, .st-d0, .st-d1, .st-d2, .st-d3, .st-d4, .st-d5, .st-d6, .st-d7, .st-d8, .st-d9, .st-da, .st-db, .st-dc, .st-dd, .st-de, .st-df, .st-dg, .st-dh, .st-di, .st-dj, .st-dk, .st-dl, .st-dm, .st-dn, .st-do, .st-dp, .st-dq, .st-dr, .st-ds, .st-dt, .st-du, .st-dv, .st-dw, .st-dx, .st-dy, .st-dz, .st-e0, .st-e1, .st-e2, .st-e3, .st-e4, .st-e5, .st-e6, .st-e7, .st-e8, .st-e9, .st-ea, .st-eb, .st-ec, .st-ed, .st-ee, .st-ef, .st-eg, .st-eh, .st-ei, .st-ej, .st-ek, .st-el, .st-em, .st-en, .st-eo, .st-ep, .st-eq, .st-er, .st-es, .st-et, .st-eu, .st-ev, .st-ew, .st-ex, .st-ey, .st-ez, .st-f0, .st-f1, .st-f2, .st-f3, .st-f4, .st-f5, .st-f6, .st-f7, .st-f8, .st-f9, .st-fa, .st-fb, .st-fc, .st-fd, .st-fe, .st-ff, .st-fg, .st-fh, .st-fi, .st-fj, .st-fk, .st-fl, .st-fm, .st-fn, .st-fo, .st-fp, .st-fq, .st-fr, .st-fs, .st-ft, .st-fu, .st-fv, .st-fw, .st-fx, .st-fy, .st-fz, .st-g0, .st-g1, .st-g2, .st-g3, .st-g4, .st-g5, .st-g6, .st-g7, .st-g8, .st-g9, .st-ga, .st-gb, .st-gc, .st-gd, .st-ge, .st-gf, .st-gg, .st-gh, .st-gi, .st-gj, .st-gk, .st-gl, .st-gm, .st-gn, .st-go, .st-gp, .st-gq, .st-gr, .st-gs, .st-gt, .st-gu, .st-gv, .st-gw, .st-gx, .st-gy, .st-gz, .st-h0, .st-h1, .st-h2, .st-h3, .st-h4, .st-h5, .st-h6, .st-h7, .st-h8, .st-h9, .st-ha, .st-hb, .st-hc, .st-hd, .st-he, .st-hf, .st-hg, .st-hh, .st-hi, .st-hj, .st-hk, .st-hl, .st-hm, .st-hn, .st-ho, .st-hp, .st-hq, .st-hr, .st-hs, .st-ht, .st-hu, .st-hv, .st-hw, .st-hx, .st-hy, .st-hz, .st-i0, .st-i1, .st-i2, .st-i3, .st-i4, .st-i5, .st-i6, .st-i7, .st-i8, .st-i9, .st-ia, .st-ib, .st-ic, .st-id, .st-ie, .st-if, .st-ig, .st-ih, .st-ii, .st-ij, .st-ik, .st-il, .st-im, .st-in, .st-io, .st-ip, .st-iq, .st-ir, .st-is, .st-it, .st-iu, .st-iv, .st-iw, .st-ix, .st-iy, .st-iz, .st-iA, .st-iB, .st-iC, .st-iD, .st-iE, .st-iF, .st-iG, .st-iH, .st-iI, .st-iJ, .st-iK, .st-iL, .st-iM, .st-iN, .st-iO, .st-iP, .st-iQ, .st-iR, .st-iS, .st-iT, .st-iU, .st-iV, .st-iW, .st-iX, .st-iY, .st-iZ, .st-i_, .st-i10, .st-i11, .st-i12, .st-i13, .st-i14, .st-i15, .st-i16, .st-i17, .st-i18, .st-i19, .st-i20, .st-i21, .st-i22, .st-i23, .st-i24, .st-i25, .st-i26, .st-i27, .st-i28, .st-i29, .st-i30, .st-i31, .st-i32, .st-i33, .st-i34, .st-i35, .st-i36, .st-i37, .st-i38, .st-i39, .st-i40, .st-i41, .st-i42, .st-i43, .st-i44, .st-i45, .st-i46, .st-i47, .st-i48, .st-i49, .st-i50, .st-i51, .st-i52, .st-i53, .st-i54, .st-i55, .st-i56, .st-i57, .st-i58, .st-i59, .st-i60, .st-i61, .st-i62, .st-i63, .st-i64, .st-i65, .st-i66, .st-i67, .st-i68, .st-i69, .st-i70, .st-i71, .st-i72, .st-i73, .st-i74, .st-i75, .st-i76, .st-i77, .st-i78, .st-i79, .st-i80, .st-i81, .st-i82, .st-i83, .st-i84, .st-i85, .st-i86, .st-i87, .st-i88, .st-i89, .st-i90, .st-i91, .st-i92, .st-i93, .st-i94, .st-i95, .st-i96, .st-i97, .st-i98, .st-i99, .st-i100, .st-i101, .st-i102, .st-i103, .st-i104, .st-i105, .st-i106, .st-i107, .st-i108, .st-i109, .st-i110, .st-i111, .st-i112, .st-i113, .st-i114, .st-i115, .st-i116, .st-i117, .st-i118, .st-i119, .st-i120, .st-i121, .st-i122, .st-i123, .st-i124, .st-i125, .st-i126, .st-i127, .st-i128, .st-i129, .st-i130, .st-i131, .st-i132, .st-i133, .st-i134, .st-i135, .st-i136, .st-i137, .st-i138, .st-i139, .st-i140, .st-i141, .st-i142, .st-i143, .st-i144, .st-i145, .st-i146, .st-i147, .st-i148, .st-i149, .st-i150, .st-i151, .st-i152, .st-i153, .st-i154, .st-i155, .st-i156, .st-i157, .st-i158, .st-i159, .st-i160, .st-i161, .st-i162, .st-i163, .st-i164, .st-i165, .st-i166, .st-i167, .st-i168, .st-i169, .st-i170, .st-i171, .st-i172, .st-i173, .st-i174, .st-i175, .st-i176, .st-i177, .st-i178, .st-i179, .st-i180, .st-i181, .st-i182, .st-i183, .st-i184, .st-i185, .st-i186, .st-i187, .st-i188, .st-i189, .st-i190, .st-i191, .st-i192, .st-i193, .st-i194, .st-i195, .st-i196, .st-i197, .st-i198, .st-i199, .st-i200, .st-i201, .st-i202, .st-i203, .st-i204, .st-i205, .st-i206, .st-i207, .st-i208, .st-i209, .st-i210, .st-i211, .st-i212, .st-i213, .st-i214, .st-i215, .st-i216, .st-i217, .st-i218, .st-i219, .st-i220, .st-i221, .st-i222, .st-i223, .st-i224, .st-i225, .st-i226, .st-i227, .st-i228, .st-i229, .st-i230, .st-i231, .st-i232, .st-i233, .st-i234, .st-i235, .st-i236, .st-i237, .st-i238, .st-i239, .st-i240, .st-i241, .st-i242, .st-i243, .st-i244, .st-i245, .st-i246, .st-i247, .st-i248, .st-i249, .st-i250, .st-i251, .st-i252, .st-i253, .st-i254, .st-i255, .st-i256, .st-i257, .st-i258, .st-i259, .st-i260, .st-i261, .st-i262, .st-i263, .st-i264, .st-i265, .st-i266, .st-i267, .st-i268, .st-i269, .st-i270, .st-i271, .st-i272, .st-i273, .st-i274, .st-i275, .st-i276, .st-i277, .st-i278, .st-i279, .st-i280, .st-i281, .st-i282, .st-i283, .st-i284, .st-i285, .st-i286, .st-i287, .st-i288, .st-i289, .st-i290, .st-i291, .st-i292, .st-i293, .st-i294, .st-i295, .st-i296, .st-i297, .st-i298, .st-i299, .st-i300, .st-i301, .st-i302, .st-i303, .st-i304, .st-i305, .st-i306, .st-i307, .st-i308, .st-i309, .st-i310, .st-i311, .st-i312, .st-i313, .st-i314, .st-i315, .st-i316, .st-i317, .st-i318, .st-i319, .st-i320, .st-i321, .st-i322, .st-i323, .st-i324, .st-i325, .st-i326, .st-i327, .st-i328, .st-i329, .st-i330, .st-i331, .st-i332, .st-i333, .st-i334, .st-i335, .st-i336, .st-i337, .st-i338, .st-i339, .st-i340, .st-i341, .st-i342, .st-i343, .st-i344, .st-i345, .st-i346, .st-i347, .st-i348, .st-i349, .st-i350, .st-i351, .st-i352, .st-i353, .st-i354, .st-i355, .st-i356, .st-i357, .st-i358, .st-i359, .st-i360, .st-i361, .st-i362, .st-i363, .st-i364, .st-i365, .st-i366, .st-i367, .st-i368, .st-i369, .st-i370, .st-i371, .st-i372, .st-i373, .st-i374, .st-i375, .st-i376, .st-i377, .st-i378, .st-i379, .st-i380, .st-i381, .st-i382, .st-i383, .st-i384, .st-i385, .st-i386, .st-i387, .st-i388, .st-i389, .st-i390, .st-i391, .st-i392, .st-i393, .st-i394, .st-i395, .st-i396, .st-i397, .st-i398, .st-i399, .st-i400, .st-i401, .st-i402, .st-i403, .st-i404, .st-i405, .st-i406, .st-i407, .st-i408, .st-i409, .st-i410, .st-i411, .st-i412, .st-i413, .st-i414, .st-i415, .st-i416, .st-i417, .st-i418, .st-i419, .st-i420, .st-i421, .st-i422, .st-i423, .st-i424, .st-i425, .st-i426, .st-i427, .st-i428, .st-i429, .st-i430, .st-i431, .st-i432, .st-i433, .st-i434, .st-i435, .st-i436, .st-i437, .st-i438, .st-i439, .st-i440, .st-i441, .st-i442, .st-i443, .st-i444, .st-i445, .st-i446, .st-i447, .st-i448, .st-i449, .st-i450, .st-i451, .st-i452, .st-i453, .st-i454, .st-i455, .st-i456, .st-i457, .st-i458, .st-i459, .st-i460, .st-i461, .st-i462, .st-i463, .st-i464, .st-i465, .st-i466, .st-i467, .st-i468, .st-i469, .st-i470, .st-i471, .st-i472, .st-i473, .st-i474, .st-i475, .st-i476, .st-i477, .st-i478, .st-i479, .st-i480, .st-i481, .st-i482, .st-i483, .st-i484, .st-i485, .st-i486, .st-i487, .st-i488, .st-i489, .st-i490, .st-i491, .st-i492, .st-i493, .st-i494, .st-i495, .st-i496, .st-i497, .st-i498, .st-i499, .st-i500, .st-i501, .st-i502, .st-i503, .st-i504, .st-i505, .st-i506, .st-i507, .st-i508, .st-i509, .st-i510, .st-i511, .st-i512, .st-i513, .st-i514, .st-i515, .st-i516, .st-i517, .st-i518, .st-i519, .st-i520, .st-i521, .st-i522, .st-i523, .st-i524, .st-i525, .st-i526, .st-i527, .st-i528, .st-i529, .st-i530, .st-i531, .st-i532, .st-i533, .st-i534, .st-i535, .st-i536, .st-i537, .st-i538, .st-i539, .st-i540, .st-i541, .st-i542, .st-i543, .st-i544, .st-i545, .st-i546, .st-i547, .st-i548, .st-i549, .st-i550, .st-i551, .st-i552, .st-i553, .st-i554, .st-i555, .st-i556, .st-i557, .st-i558, .st-i559, .st-i560, .st-i561, .st-i562, .st-i563, .st-i564, .st-i565, .st-i566, .st-i567, .st-i568, .st-i569, .st-i570, .st-i571, .st-i572, .st-i573, .st-i574, .st-i575, .st-i576, .st-i577, .st-i578, .st-i579, .st-i580, .st-i581, .st-i582, .st-i583, .st-i584, .st-i585, .st-i586, .st-i587, .st-i588, .st-i589, .st-i590, .st-i591, .st-i592, .st-i593, .st-i594, .st-i595, .st-i596, .st-i597, .st-i598, .st-i599, .st-i600, .st-i601, .st-i602, .st-i603, .st-i604, .st-i605, .st-i606, .st-i607, .st-i608, .st-i609, .st-i610, .st-i611, .st-i612, .st-i613, .st-i614, .st-i615, .st-i616, .st-i617, .st-i618, .st-i619, .st-i620, .st-i621, .st-i622, .st-i623, .st-i624, .st-i625, .st-i626, .st-i627, .st-i628, .st-i629, .st-i630, .st-i631, .st-i632, .st-i633, .st-i634, .st-i635, .st-i636, .st-i637, .st-i638, .st-i639, .st-i640, .st-i641, .st-i642, .st-i643, .st-i644, .st-i645, .st-i646, .st-i647, .st-i648, .st-i649, .st-i650, .st-i651, .st-i652, .st-i653, .st-i654, .st-i655, .st-i656, .st-i657, .st-i658, .st-i659, .st-i660, .st-i661, .st-i662, .st-i663, .st-i664, .st-i665, .st-i666, .st-i667, .st-i668, .st-i669, .st-i670, .st-i671, .st-i672, .st-i673, .st-i674, .st-i675, .st-i676, .st-i677, .st-i678, .st-i679, .st-i680, .st-i681, .st-i682, .st-i683, .st-i684, .st-i685, .st-i686, .st-i687, .st-i688, .st-i689, .st-i690, .st-i691, .st-i692, .st-i693, .st-i694, .st-i695, .st-i696, .st-i697, .st-i698, .st-i699, .st-i700, .st-i701, .st-i702, .st-i703, .st-i704, .st-i705, .st-i706, .st-i707, .st-i708, .st-i709, .st-i710, .st-i711, .st-i712, .st-i713, .st-i714, .st-i715, .st-i716, .st-i717, .st-i718, .st-i719, .st-i720, .st-i721, .st-i722, .st-i723, .st-i724, .st-i725, .st-i726, .st-i727, .st-i728, .st-i729, .st-i730, .st-i731, .st-i732, .st-i733, .st-i734, .st-i735, .st-i736, .st-i737, .st-i738, .st-i739, .st-i740, .st-i741, .st-i742, .st-i743, .st-i744, .st-i745, .st-i746, .st-i747, .st-i748, .st-i749, .st-i750, .st-i751, .st-i752, .st-i753, .st-i754, .st-i755, .st-i756, .st-i757, .st-i758, .st-i759, .st-i760, .st-i761, .st-i762, .st-i763, .st-i764, .st-i765, .st-i766, .st-i767, .st-i768, .st-i769, .st-i770, .st-i771, .st-i772, .st-i773, .st-i774, .st-i775, .st-i776, .st-i777, .st-i778, .st-i779, .st-i780, .st-i781, .st-i782, .st-i783, .st-i784, .st-i785, .st-i786, .st-i787, .st-i788, .st-i789, .st-i790, .st-i791, .st-i792, .st-i793, .st-i794, .st-i795, .st-i796, .st-i797, .st-i798, .st-i799, .st-i800, .st-i801, .st-i802, .st-i803, .st-i804, .st-i805, .st-i806, .st-i807, .st-i808, .st-i809, .st-i810, .st-i811, .st-i812, .st-i813, .st-i814, .st-i815, .st-i816, .st-i817, .st-i818, .st-i819, .st-i820, .st-i821, .st-i822, .st-i823, .st-i824, .st-i825, .st-i826, .st-i827, .st-i828, .st-i829, .st-i830, .st-i831, .st-i832, .st-i833, .st-i834, .st-i835, .st-i836, .st-i837, .st-i838, .st-i839, .st-i840, .st-i841, .st-i842, .st-i843, .st-i844, .st-i845, .st-i846, .st-i847, .st-i848, .st-i849, .st-i850, .st-i851, .st-i852, .st-i853, .st-i854, .st-i855, .st-i856, .st-i857, .st-i858, .st-i859, .st-i860, .st-i861, .st-i862, .st-i863, .st-i864, .st-i865, .st-i866, .st-i867, .st-i868, .st-i869, .st-i870, .st-i871, .st-i872, .st-i873, .st-i874, .st-i875, .st-i876, .st-i877, .st-i878, .st-i879, .st-i880, .st-i881, .st-i882, .st-i883, .st-i884, .st-i885, .st-i886, .st-i887, .st-i888, .st-i889, .st-i890, .st-i891, .st-i892, .st-i893, .st-i894, .st-i895, .st-i896, .st-i897, .st-i898, .st-i899, .st-i900, .st-i901, .st-i902, .st-i903, .st-i904, .st-i905, .st-i906, .st-i907, .st-i908, .st-i909, .st-i910, .st-i911, .st-i912, .st-i913, .st-i914, .st-i915, .st-i916, .st-i917, .st-i918, .st-i919, .st-i920, .st-i921, .st-i922, .st-i923, .st-i924, .st-i925, .st-i926, .st-i927, .st-i928, .st-i929, .st-i930, .st-i931, .st-i932, .st-i933, .st-i934, .st-i935, .st-i936, .st-i937, .st-i938, .st-i939, .st-i940, .st-i941, .st-i942, .st-i943, .st-i944, .st-i945, .st-i946, .st-i947, .st-i948, .st-i949, .st-i950, .st-i951, .st-i952, .st-i953, .st-i954, .st-i955, .st-i956, .st-i957, .st-i958, .st-i959, .st-i960, .st-i961, .st-i962, .st-i963, .st-i964, .st-i965, .st-i966, .st-i967, .st-i968, .st-i969, .st-i970, .st-i971, .st-i972, .st-i973, .st-i974, .st-i975, .st-i976, .st-i977, .st-i978, .st-i979, .st-i980, .st-i981, .st-i982, .st-i983, .st-i984, .st-i985, .st-i986, .st-i987, .st-i988, .st-i989, .st-i990, .st-i991, .st-i992, .st-i993, .st-i994, .st-i995, .st-i996, .st-i997, .st-i998, .st-i999, .st-i1000 {
        color: var(--text-color) !important;
    }
    </style>
    """, unsafe_allow_html=True)

# -----------------------
# Voice Functions
# -----------------------
def tts_play(text, language="en"):
    """Play TTS audio"""
    try:
        tts_lang = "en" if language == "en" else "ta"
        tts = gTTS(text=text, lang=tts_lang)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            tts.save(fp.name)
            st.audio(fp.name, format="audio/mp3", start_time=0)
    except Exception:
        pass

def record_audio_sync(lang="en-IN"):
    """Synchronous audio recording"""
    try:
        r = sr.Recognizer()
        with sr.Microphone() as source:
            st.session_state.voice_status = get_text('listening')
            st.session_state.voice_recording = True
            audio = r.listen(source, timeout=5, phrase_time_limit=10)
            st.session_state.voice_recording = False
            st.session_state.voice_status = get_text('processing')
            text = r.recognize_google(audio, language=lang)
            return text, None
    except sr.WaitTimeoutError:
        return None, get_text('no_speech')
    except sr.UnknownValueError:
        return None, get_text('not_understand')
    except sr.RequestError:
        return None, get_text('recognition_error')
    except Exception as e:
        return None, str(e)

# -----------------------
# AI Response Functions
# -----------------------
def test_groq_api(api_key, model):
    """Test if Groq API key is valid"""
    try:
        client = groq.Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Hello"}],
            temperature=0.5,
            max_tokens=5
        )
        return True, response.choices[0].message.content
    except Exception as e:
        return False, str(e)

def ask_groq(query, api_key, language="en", model=DEFAULT_MODEL):
    """Ask question to Groq API"""
    try:
        client = groq.Groq(api_key=api_key)
        system_prompt = f"""You are VMKVEC AI Assistant, a helpful college information guide for Vinayaka Mission's Kirupananda Variyar Engineering College.
        Use the following dataset to answer questions accurately. If the information isn't in the dataset, say you don't have that information.
        Respond in { 'English' if language == 'en' else 'Tamil' }.
        Dataset: {json.dumps(combined_dataset, ensure_ascii=False)}"""
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ],
            temperature=0.7,
            max_tokens=1024
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return None

def fallback_answer(query, language="en"):
    """Fallback response using dataset"""
    query_lower = query.lower()
    
    if "fee" in query_lower or "cost" in query_lower:
        return json.dumps(fees_dataset, indent=2, ensure_ascii=False)
    elif "faculty" in query_lower or "staff" in query_lower or "hod" in query_lower:
        return json.dumps(faculty_dataset, indent=2, ensure_ascii=False)
    elif "facilit" in query_lower or "lab" in query_lower or "hostel" in query_lower:
        return json.dumps(facilities_dataset, indent=2, ensure_ascii=False)
    elif "place" in query_lower or "recruit" in query_lower:
        return json.dumps(placement_dataset, indent=2, ensure_ascii=False)
    elif "college" in query_lower or "overview" in query_lower or "contact" in query_lower:
        return json.dumps(college_dataset, indent=2, ensure_ascii=False)
    else:
        return "I'm sorry, I don't have information about that. Please ask about fees, faculty, facilities, placements, or college overview."

# -----------------------
# Enhanced Authentication Pages with Better Styling
# -----------------------
def login_page():
    """Enhanced login page with logo and better styling"""
    st.markdown(get_auth_logo(), unsafe_allow_html=True)
    
    st.markdown("""
    <div class="auth-container">
        <div class="auth-title">🔐 Login to VMKVEC AI</div>
    """, unsafe_allow_html=True)
    
    # Username input with better styling
    st.markdown('<div class="input-container">', unsafe_allow_html=True)
    username = st.text_input(
        "👤 Username", 
        placeholder="Enter your username",
        key="login_username"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Password input with better styling
    st.markdown('<div class="input-container">', unsafe_allow_html=True)
    password = st.text_input(
        "🔒 Password", 
        type="password", 
        placeholder="Enter your password",
        key="login_password"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Login button
    if st.button("🚀 Login", key="login_btn", use_container_width=True):
        if username and password:
            if verify_user(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.messages = []
                st.success("✅ Logged in successfully!")
                time.sleep(1)
                st.rerun()
            else:
                st.error("❌ Invalid username or password")
        else:
            st.warning("⚠ Please fill in all fields")
    
    # Sign up button
    if st.button("📝 Don't have an account? Sign Up", key="signup_redirect", use_container_width=True):
        st.session_state.show_signup = True
        st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def signup_page():
    """Enhanced signup page with logo and better styling"""
    st.markdown(get_auth_logo(), unsafe_allow_html=True)
    
    st.markdown("""
    <div class="auth-container">
        <div class="auth-title">📝 Sign Up for VMKVEC AI</div>
    """, unsafe_allow_html=True)
    
    # Username input
    st.markdown('<div class="input-container">', unsafe_allow_html=True)
    username = st.text_input(
        "👤 Choose Username", 
        placeholder="Enter a username",
        key="signup_username"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Email input
    st.markdown('<div class="input-container">', unsafe_allow_html=True)
    email = st.text_input(
        "📧 Email", 
        placeholder="Enter your email",
        key="signup_email"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Password input
    st.markdown('<div class="input-container">', unsafe_allow_html=True)
    password = st.text_input(
        "🔒 Choose Password", 
        type="password", 
        placeholder="Create a password",
        key="signup_password"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Create account button
    if st.button("🚀 Create Account", key="signup_btn", use_container_width=True):
        if username and email and password:
            if create_user(username, email, password):
                st.success("✅ Account created successfully! Please login.")
                time.sleep(1)
                st.session_state.show_signup = False
                st.rerun()
            else:
                st.error("❌ Username or email already exists")
        else:
            st.warning("⚠ Please fill in all fields")
    
    # Login button
    if st.button("🔐 Already have an account? Login", key="login_redirect", use_container_width=True):
        st.session_state.show_signup = False
        st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

# -----------------------
# Chat History Management
# -----------------------
CHAT_HISTORY_DIR = Path("chat_history")
CHAT_HISTORY_DIR.mkdir(exist_ok=True)

def save_chat_history(session_id, messages):
    """Save chat history"""
    try:
        file_path = CHAT_HISTORY_DIR / f"{session_id}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump({
                "session_id": session_id,
                "timestamp": datetime.now().isoformat(),
                "messages": messages
            }, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def load_chat_history(session_id):
    """Load chat history"""
    try:
        file_path = CHAT_HISTORY_DIR / f"{session_id}.json"
        if file_path.exists():
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("messages", [])
    except Exception:
        pass
    return []

def get_all_chat_sessions():
    """Get all saved chat sessions"""
    sessions = []
    try:
        for file_path in CHAT_HISTORY_DIR.glob("*.json"):
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                sessions.append({
                    "session_id": data["session_id"],
                    "timestamp": data["timestamp"],
                    "preview": data["messages"][0]["text"][:50] + "..." if data["messages"] else "Empty"
                })
        sessions.sort(key=lambda x: x["timestamp"], reverse=True)
    except Exception:
        pass
    return sessions

def delete_chat_history(session_id):
    """Delete specific chat session"""
    try:
        file_path = CHAT_HISTORY_DIR / f"{session_id}.json"
        if file_path.exists():
            file_path.unlink()
            return True
    except Exception:
        pass
    return False

def delete_all_chat_history():
    """Delete all chat history"""
    try:
        for file_path in CHAT_HISTORY_DIR.glob("*.json"):
            file_path.unlink()
        return True
    except Exception:
        return False

# -----------------------
# API Key Management Page (Moved from Settings)
# -----------------------
def api_key_page():
    st.markdown(f"### 🔑 {get_text('groq_api')}")
    
    st.info(get_text('groq_help'))
    
    current_api_key = st.session_state.get("groq_api_key", "")
    
    api_key = st.text_input(
        get_text('enter_api_key'),
        type="password",
        value=current_api_key,
        placeholder=get_text('groq_placeholder'),
        key="api_key_input"
    )
    
    st.markdown(f"#### {get_text('available_models')}")
    selected_model = st.selectbox(
        get_text('select_model'),
        AVAILABLE_MODELS,
        index=AVAILABLE_MODELS.index(st.session_state.get("selected_model", DEFAULT_MODEL))
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button(get_text('test_api'), use_container_width=True):
            if api_key:
                is_valid, message = test_groq_api(api_key, selected_model)
                if is_valid:
                    st.session_state.groq_api_key = api_key
                    st.session_state.selected_model = selected_model
                    st.session_state.api_key_status = "verified"
                    st.success(f"✅ {get_text('api_verified')} with model: {selected_model}")
                else:
                    st.session_state.api_key_status = "invalid"
                    st.error(f"{get_text('api_invalid')}: {message}")
            else:
                st.warning(get_text('api_missing'))
    
    with col2:
        if st.button("💾 Save API Key", use_container_width=True):
            if api_key:
                st.session_state.groq_api_key = api_key
                st.session_state.selected_model = selected_model
                st.success("API Key and model saved successfully!")
            else:
                st.warning("Please enter an API key to save")
    
    # Display API key status
    if st.session_state.get("groq_api_key"):
        if st.session_state.get("api_key_status") == "verified":
            st.markdown(f'<div class="api-status-verified">✅ API Key is verified and working with model: {st.session_state.get("selected_model", DEFAULT_MODEL)}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="api-status-missing">⚠ API Key is saved but not verified</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="api-status-missing">⚠ No API Key provided - Using fallback mode</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### ℹ About Fallback Mode")
    st.info("When no valid Groq API key is provided, the chatbot will use the built-in college dataset to answer your questions. This provides basic information about departments, fees, placements, and facilities.")

# -----------------------
# COMPLETELY FIXED Settings Page with All Text Visible
# -----------------------
def settings_page():
    st.markdown('<div class="settings-section">', unsafe_allow_html=True)
    
    # Main title
    st.markdown(f'<div class="settings-title">⚙ {get_text("settings")}</div>', unsafe_allow_html=True)
    
    # Language Section
    st.markdown(f'### {get_text("language")}')
    st.markdown(f'**{get_text("select_language")}**')
    
    language = st.radio(
        "",
        ["English", "Tamil"],
        index=0 if st.session_state.language == "en" else 1,
        key="settings_language"
    )
    
    st.markdown("---")
    
    # Voice Settings Section
    st.markdown(f'### {get_text("voice_settings")}')
    
    auto_tts = st.checkbox(
        get_text('auto_voice'),
        value=st.session_state.auto_tts,
        help=get_text('auto_help')
    )
    
    st.markdown(f'#### {get_text("voice_input_settings")}')
    
    enable_voice = st.checkbox(
        get_text('enable_voice'),
        value=st.session_state.get('enable_voice', True),
        help="Enable or disable voice input functionality"
    )
    
    st.markdown(f'**{get_text("voice_language")}**')
    voice_language = st.radio(
        "",
        ["English", "Tamil", "Both"],
        index=0 if st.session_state.get('voice_language', 'English') == 'English' else 1 if st.session_state.get('voice_language', 'English') == 'Tamil' else 2,
        key="voice_lang_setting"
    )
    
    # Save button
    if st.button(get_text('save_settings'), use_container_width=True, type="primary"):
        st.session_state.language = "en" if language == "English" else "ta"
        st.session_state.auto_tts = auto_tts
        st.session_state.enable_voice = enable_voice
        st.session_state.voice_language = voice_language
        st.success("✅ Settings saved successfully!")
        time.sleep(1)
        st.session_state.show_settings = False
        st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

# -----------------------
# Contact Page - MODIFIED: Now adds to chat instead of showing below
# -----------------------
def get_contact_response():
    """Get formatted contact information for chat"""
    contact_info = college_dataset["college_overview"]["contact"]
    
    response = f"""
**📞 Contact Information - VMKVEC**

**Phone:** {contact_info['phone']}

**Email:** {contact_info['email']}

**Website:** {contact_info['website']}

**Address:** {contact_info['address']}

*For the most up-to-date information, please visit our official website.*
    """
    return response

# -----------------------
# About Chatbot Page - MODIFIED: Now adds to chat instead of showing below
# -----------------------
def get_about_response():
    """Get formatted about information for chat"""
    response = f"""
**{get_text('about_chatbot')}**

{get_text('chatbot_info')}

**{get_text('features')}**
{get_text('feature_list')}

**{get_text('how_to_use')}**
{get_text('usage_guide')}
    """
    return response

# -----------------------
# Profile Section with Collapsible Options - UPDATED
# -----------------------
def profile_section():
    """Collapsible profile section at the bottom of the sidebar - UPDATED"""
    if "profile_expanded" not in st.session_state:
        st.session_state.profile_expanded = False
    
    if st.button(f"👤 {st.session_state.username}", key="profile_toggle", use_container_width=True):
        st.session_state.profile_expanded = not st.session_state.profile_expanded
        st.rerun()
    
    if st.session_state.profile_expanded:
        st.markdown("""
            <div class="profile-actions">
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("⚙ Settings", key="profile_settings_btn", use_container_width=True):
                st.session_state.show_settings = True
                st.session_state.show_contact = False
                st.session_state.show_about = False
                st.session_state.show_api = False
                st.rerun()
            if st.button("📞 Contact", key="profile_contact_btn", use_container_width=True):
                # Add contact info to chat instead of showing below
                contact_response = get_contact_response()
                st.session_state.messages.append({"role": "user", "text": "Show contact information"})
                st.session_state.messages.append({"role": "assistant", "text": contact_response})
                save_chat_history(st.session_state.session_id, st.session_state.messages)
                st.session_state.profile_expanded = False
                st.rerun()
        with col2:
            if st.button("🤖 About", key="profile_about_btn", use_container_width=True):
                # Add about info to chat instead of showing below
                about_response = get_about_response()
                st.session_state.messages.append({"role": "user", "text": "Tell me about this chatbot"})
                st.session_state.messages.append({"role": "assistant", "text": about_response})
                save_chat_history(st.session_state.session_id, st.session_state.messages)
                st.session_state.profile_expanded = False
                st.rerun()
            if st.button("🔑 API Key", key="profile_api_btn", use_container_width=True):
                st.session_state.show_api = True
                st.session_state.show_settings = False
                st.session_state.show_contact = False
                st.session_state.show_about = False
                st.rerun()
        
        if st.button(f" {get_text('logout')}", key="profile_logout_btn", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.messages = []
            st.session_state.profile_expanded = False
            st.rerun()
        
        st.markdown("</div>", unsafe_allow_html=True)

# -----------------------
# Enhanced Response Handler - FIXED
# -----------------------
def get_ai_response(query, language="en"):
    """Get response from AI with proper fallback handling"""
    api_key = st.session_state.get("groq_api_key", "")
    model = st.session_state.get("selected_model", DEFAULT_MODEL)
    
    # First try Groq API
    if api_key:
        response = ask_groq(query, api_key, language, model)
        if response:
            return response, "groq"
    
    # Fallback to dataset
    fallback_response = fallback_answer(query, language)
    return fallback_response, "fallback"

# -----------------------
# Main Application - UPDATED
# -----------------------
def main():
    init_db()
    
    st.set_page_config(
        page_title="VMKVEC AI Assistant",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    premium_css()
    
    # Initialize session state
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "show_signup" not in st.session_state:
        st.session_state.show_signup = False
    if "username" not in st.session_state:
        st.session_state.username = ""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    if "language" not in st.session_state:
        st.session_state.language = "en"
    if "auto_tts" not in st.session_state:
        st.session_state.auto_tts = False
    if "voice_status" not in st.session_state:
        st.session_state.voice_status = get_text('ready_listen')
    if "groq_api_key" not in st.session_state:
        st.session_state.groq_api_key = ""
    if "selected_model" not in st.session_state:
        st.session_state.selected_model = DEFAULT_MODEL
    if "voice_recording" not in st.session_state:
        st.session_state.voice_recording = False
    if "voice_trigger" not in st.session_state:
        st.session_state.voice_trigger = 0
    if "last_response_played" not in st.session_state:
        st.session_state.last_response_played = ""
    if "show_settings" not in st.session_state:
        st.session_state.show_settings = False
    if "show_contact" not in st.session_state:
        st.session_state.show_contact = False
    if "show_about" not in st.session_state:
        st.session_state.show_about = False
    if "show_api" not in st.session_state:
        st.session_state.show_api = False
    if "enable_voice" not in st.session_state:
        st.session_state.enable_voice = True
    if "voice_language" not in st.session_state:
        st.session_state.voice_language = "English"
    if "profile_expanded" not in st.session_state:
        st.session_state.profile_expanded = False
    if "api_key_status" not in st.session_state:
        st.session_state.api_key_status = "missing"
    
    if not st.session_state.logged_in:
        if st.session_state.show_signup:
            signup_page()
        else:
            login_page()
        return
    
    with st.sidebar:
        st.markdown(get_college_logo_small(), unsafe_allow_html=True)
        
        if st.button(f" {get_text('new_chat')}", use_container_width=True, key="new_chat_btn"):
            save_chat_history(st.session_state.session_id, st.session_state.messages)
            st.session_state.messages = []
            st.session_state.session_id = str(uuid.uuid4())
            st.session_state.voice_status = get_text('ready_listen')
            st.session_state.last_response_played = ""
            st.rerun()
        
        st.markdown("---")
        
        st.markdown(f"### {get_text('chat_history')}")
        
        sessions = get_all_chat_sessions()
        if sessions:
            for session in sessions[:8]:
                session_time = datetime.fromisoformat(session['timestamp'])
                now = datetime.now()
                time_diff = now - session_time
                
                if time_diff.days == 0:
                    time_label = get_text('today')
                elif time_diff.days == 1:
                    time_label = get_text('yesterday')
                else:
                    time_label = f"{time_diff.days} {get_text('days_ago')}"
                
                col1, col2 = st.columns([3, 1])
                with col1:
                    if st.button(
                        f"💬 {session['preview']}\n⏰ {time_label}", 
                        key=f"load_{session['session_id']}", 
                        use_container_width=True,
                        help=f"Loaded: {session_time.strftime('%Y-%m-%d %H:%M')}"
                    ):
                        save_chat_history(st.session_state.session_id, st.session_state.messages)
                        st.session_state.messages = load_chat_history(session["session_id"])
                        st.session_state.session_id = session["session_id"]
                        st.session_state.last_response_played = ""
                        st.rerun()
                with col2:
                    if st.button("❌", key=f"del_{session['session_id']}"):
                        delete_chat_history(session["session_id"])
                        st.rerun()
        else:
            st.info("No chat history yet")
        
        st.markdown("---")
        
        # NEW COLLEGE SITE BUTTON - Added below delete function as requested
        if st.button(f" {get_text('college_site_btn')}", use_container_width=True, key="college_site_btn"):
            image_html, text_content, has_image = get_college_site_response()
            
            # Add user message
            st.session_state.messages.append({"role": "user", "text": "Show college site information and image"})
            
            # Add assistant message with proper HTML handling
            assistant_response = {
                "role": "assistant", 
                "text": text_content,
                "image_html": image_html,
                "has_image": has_image
            }
            st.session_state.messages.append(assistant_response)
            
            save_chat_history(st.session_state.session_id, st.session_state.messages)
            st.rerun()
        
        if st.button(f"🗑 {get_text('delete_all')}", use_container_width=True, key="delete_all_btn"):
            if delete_all_chat_history():
                st.success(get_text('all_deleted'))
                time.sleep(1)
                st.rerun()
        
        st.markdown("---")
        
        profile_section()  # Moved to the bottom of the sidebar
    
    st.markdown('<div class="main-container">', unsafe_allow_html=True)
    
    st.markdown(get_college_logo(), unsafe_allow_html=True)
    
    if len(st.session_state.messages) == 0:
        st.markdown(f"""
            <div class="welcome-message">
                <h1>{get_text('welcome')}</h1>
                <p style="font-size: 1.2em; margin: 15px 0;">{get_text('subtitle')}</p>
                <p style="font-size: 1em; color: #333333;">Ask about departments, fees, faculty, facilities, placements!</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="quick-actions">', unsafe_allow_html=True)
        st.markdown(f"### {get_text('quick_actions')}")
        
        quick_questions = [
            get_text('departments'),
            get_text('fees'),
            get_text('placements'),
            get_text('facilities'),
            get_text('hods'),
            get_text('contact')
        ]
        
        cols = st.columns(2)
        for i, question in enumerate(quick_questions):
            with cols[i % 2]:
                if st.button(question, key=f"quick_{i}", use_container_width=True):
                    st.session_state.messages.append({"role": "user", "text": question})
                    
                    with st.spinner(get_text('thinking')):
                        response, response_type = get_ai_response(question, st.session_state.language)
                    
                    if response:
                        st.session_state.messages.append({"role": "assistant", "text": response})
                        if st.session_state.auto_tts:
                            tts_play(response, st.session_state.language)
                    
                    save_chat_history(st.session_state.session_id, st.session_state.messages)
                    st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.messages:
            if message["role"] == "user":
                st.markdown(f"""
                    <div class="chat-message chat-user">
                        <strong>👤 {get_text('you')}:</strong><br>
                        {message['text']}
                    </div>
                """, unsafe_allow_html=True)
            else:
                # Handle assistant messages with images
                if "has_image" in message and message["has_image"]:
                    # Display image HTML first
                    st.markdown(message["image_html"], unsafe_allow_html=True)
                    # Then display the text content
                    st.markdown(f"""
                        <div class="chat-message chat-bot">
                            <strong>🤖 VMKVEC AI:</strong><br>
                            {message['text']}
                        </div>
                    """, unsafe_allow_html=True)
                else:
                    # Regular assistant message
                    st.markdown(f"""
                        <div class="chat-message chat-bot">
                            <strong>🤖 VMKVEC AI:</strong><br>
                            {message['text']}
                        </div>
                    """, unsafe_allow_html=True)
    
    if (st.session_state.messages and 
        st.session_state.messages[-1]["role"] == "assistant" and
        st.session_state.auto_tts and
        st.session_state.messages[-1]["text"] != st.session_state.last_response_played):
        
        latest_response = st.session_state.messages[-1]["text"]
        st.session_state.last_response_played = latest_response
        tts_play(latest_response, st.session_state.language)
    
    st.markdown("---")
    st.markdown(f"### {get_text('type_message')}")
    
    user_input = st.text_input(
        "Ask anything about VMKVEC:",
        placeholder=get_text('placeholder'),
        key="text_input_main",
        label_visibility="collapsed"
    )
    
    col_send, col_mic, col_save = st.columns([4, 1, 2])
    
    with col_send:
        if st.button(get_text('send'), use_container_width=True, key="send_main_btn"):
            if user_input.strip():
                st.session_state.messages.append({"role": "user", "text": user_input})
                
                with st.spinner(get_text('thinking')):
                    response, response_type = get_ai_response(user_input, st.session_state.language)
                
                if response:
                    st.session_state.messages.append({"role": "assistant", "text": response})
                    if st.session_state.auto_tts:
                        tts_play(response, st.session_state.language)
                
                save_chat_history(st.session_state.session_id, st.session_state.messages)
                st.rerun()
    
    with col_mic:
        if st.session_state.enable_voice:
            if st.button("🎤", use_container_width=True, key="mic_btn"):
                lang_code = "en-IN" if st.session_state.voice_language == "English" else "ta-IN" if st.session_state.voice_language == "Tamil" else "en-IN"
                with st.spinner(get_text('listening')):
                    text, error = record_audio_sync(lang_code)
                    if text:
                        st.session_state.messages.append({"role": "user", "text": text})
                        
                        with st.spinner(get_text('thinking')):
                            response, response_type = get_ai_response(text, st.session_state.language)
                        
                        if response:
                            st.session_state.messages.append({"role": "assistant", "text": response})
                            if st.session_state.auto_tts:
                                tts_play(response, st.session_state.language)
                        
                        save_chat_history(st.session_state.session_id, st.session_state.messages)
                        st.success(f"{get_text('captured')}: {text}")
                        st.rerun()
                    elif error:
                        st.error(error)
    
    with col_save:
        if st.button(get_text('save'), use_container_width=True, key="save_chat_btn"):
            save_chat_history(st.session_state.session_id, st.session_state.messages)
            st.success(get_text('saved'))
    
    if st.session_state.voice_recording:
        st.markdown(f'<div class="recording-indicator">{st.session_state.voice_status}</div>', unsafe_allow_html=True)
    
    # Display dynamic pages in the main interface (only settings and API key pages show below)
    if st.session_state.show_settings:
        st.markdown("---")
        settings_page()
    
    if st.session_state.show_api:
        st.markdown("---")
        api_key_page()
    
    # Contact and About are now handled in the chat area, so we don't show them below
    
    st.markdown("---")
    st.markdown(get_college_logo_footer(), unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()