from http.server import HTTPServer, SimpleHTTPRequestHandler
import webbrowser
from datetime import datetime

PORT = 8000
NAME = "TIMELESS"

HTML_PAGE = f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8"/>
<title>{NAME} – Monatskalender</title>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<style>
  body {{
    font-family: 'Segoe UI', Roboto, Arial, sans-serif;
    margin: 0; padding: 20px;
    background: linear-gradient(120deg, #a1c4fd, #c2e9fb);
    transition: background 0.3s ease, color 0.3s ease;
    color: #000000;
  }}
  h1 {{
    text-align: center;
    font-size: 2rem;
    margin-bottom: 10px;
  }}
  .controls {{
    display: flex;
    justify-content: space-between;
    max-width: 1000px;
    margin: 0 auto 10px auto;
    align-items: center;
  }}
  .controls button {{
    padding: 5px 12px;
    border-radius: 6px;
    background: #1976d2;
    color: white;
    border: none;
    cursor: pointer;
  }}
  .controls button:hover {{
    background: #1565c0;
  }}
  .calendar {{
    max-width: 1000px;
    margin: 0 auto;
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 10px;
  }}
  .day {{
    background: #ffffffdd;
    border-radius: 10px;
    padding: 10px;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    min-height: 120px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    transition: all 0.2s ease;
    color: inherit;
  }}
  .day:hover {{
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(0,0,0,0.2);
  }}
  .day .date {{
    font-weight: bold;
    font-size: 0.9rem;
    text-align: right;
  }}
  .events {{
    margin-top: 5px;
    flex-grow: 1;
  }}
  .event {{
    padding: 5px 7px;
    border-radius: 6px;
    font-size: 0.8rem;
    margin-bottom: 4px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    cursor: pointer;
    color: white;
  }}
  .event button {{
    background: transparent;
    border: none;
    color: #b71c1c;
    font-weight: bold;
    cursor: pointer;
  }}
  .add-event {{
    display: flex;
    justify-content: center;
    flex-wrap: wrap;
    gap: 5px;
    margin: 10px auto;
  }}
  .add-event input, .add-event select, .add-event button {{
    padding: 5px 8px;
    border-radius: 5px;
    border: 1px solid #ccc;
    font-size: 0.9rem;
  }}
  .add-event button {{
    background: #1976d2;
    color: white;
    border: none;
    cursor: pointer;
  }}
  .add-event button:hover {{
    background: #1565c0;
  }}
  /* Modal */
  .modal {{
    display: none;
    position: fixed;
    z-index: 100;
    left: 0; top: 0;
    width: 100%; height: 100%;
    background: rgba(0,0,0,0.6);
    justify-content: center; align-items: center;
  }}
  .modal-content {{
    background: white;
    padding: 20px;
    border-radius: 10px;
    max-width: 400px;
    width: 90%;
    color: black;
  }}
  .modal-content h3 {{
    margin-top: 0;
  }}
  .modal-close {{
    float: right;
    cursor: pointer;
    font-weight: bold;
    font-size: 18px;
  }}
  .bg-picker {{
    text-align: center;
    margin-bottom: 10px;
  }}
  .color-pickers {{
    margin-top: 5px;
    text-align: center;
  }}
</style>
</head>
<body>
<div class="bg-picker">
  Hintergrundfarbe: 
  <input type="color" id="bgcolor" value="#a1c4fd" onchange="changeBgColor()">
  Schriftfarbe: 
  <input type="color" id="textcolor" value="#000000" onchange="changeTextColor()">
</div>

<div class="controls">
    <button onclick="prevMonth()">&lt;</button>
    <h1 id="month-title"></h1>
    <button onclick="nextMonth()">&gt;</button>
</div>

<div class="add-event">
    <input id="title" type="text" placeholder="Titel">
    <input id="time" type="time" value="12:00">
    <input id="location" type="text" placeholder="Ort">
    <input id="description" type="text" placeholder="Beschreibung">
    <input id="color" type="color" value="#1976d2">
    <button onclick="addEvent()">Hinzufügen</button>
</div>

<div class="calendar" id="calendar"></div>

<!-- Modal -->
<div class="modal" id="event-modal">
    <div class="modal-content">
        <span class="modal-close" onclick="closeModal()">×</span>
        <h3 id="modal-title"></h3>
        <p><strong>Zeit:</strong> <span id="modal-time"></span></p>
        <p><strong>Ort:</strong> <span id="modal-location"></span></p>
        <p><strong>Beschreibung:</strong> <span id="modal-description"></span></p>
    </div>
</div>

<script>
const MONTHS = ["Januar","Februar","März","April","Mai","Juni","Juli","August","September","Oktober","November","Dezember"];
const WEEKDAYS = ["So","Mo","Di","Mi","Do","Fr","Sa"];

let now = new Date();
let currentMonth = now.getMonth();
let currentYear = now.getFullYear();

function loadEvents() {{
    return JSON.parse(localStorage.getItem("timeless_events") || "[]");
}}
function saveEvents(events) {{
    localStorage.setItem("timeless_events", JSON.stringify(events));
}}

function generateCalendar(month, year) {{
    const calendar = document.getElementById("calendar");
    calendar.innerHTML = "";
    const daysInMonth = new Date(year, month+1, 0).getDate();
    document.getElementById("month-title").innerText = MONTHS[month] + " " + year;

    for(let i=1; i<=daysInMonth; i++) {{
        const dayDiv = document.createElement("div");
        dayDiv.className = "day";
        const dateStr = `${{year}}-${{String(month+1).padStart(2,'0')}}-${{String(i).padStart(2,'0')}}`;
        dayDiv.dataset.date = dateStr;
        const weekday = WEEKDAYS[new Date(year, month, i).getDay()];
        dayDiv.innerHTML = `<div class="date">${{i}} ${{weekday}}</div><div class="events"></div>`;
        calendar.appendChild(dayDiv);
        renderDayEvents(dayDiv);
        dayDiv.onclick = () => selectDay(dateStr);
    }}
}}

function renderDayEvents(dayDiv) {{
    const date = dayDiv.dataset.date;
    const eventsDiv = dayDiv.querySelector(".events");
    eventsDiv.innerHTML = "";
    const events = loadEvents().filter(e => e.date === date);
    events.forEach((ev, idx) => {{
        const evDiv = document.createElement("div");
        evDiv.className = "event";
        evDiv.style.backgroundColor = ev.color;
        evDiv.style.color = getContrastYIQ(ev.color);
        evDiv.innerHTML = `<span>${{ev.time}} ${{ev.title}}</span><button onclick="deleteEvent('${{date}}',${{idx}})">×</button>`;
        evDiv.onclick = (e) => {{
            if(e.target.tagName!=="BUTTON") showModal(ev);
        }};
        eventsDiv.appendChild(evDiv);
    }});
}}

// Berechnet automatisch Kontrastfarbe (weiß oder schwarz) je nach Hintergrund
function getContrastYIQ(hexcolor) {{
    hexcolor = hexcolor.replace("#","");
    let r = parseInt(hexcolor.substr(0,2),16);
    let g = parseInt(hexcolor.substr(2,2),16);
    let b = parseInt(hexcolor.substr(4,2),16);
    let yiq = ((r*299)+(g*587)+(b*114))/1000;
    return (yiq >= 128) ? "#000000" : "#ffffff";
}}

function selectDay(date) {{
    document.getElementById("title").dataset.date = date;
}}

function addEvent() {{
    const titleInput = document.getElementById("title");
    const title = titleInput.value.trim();
    const time = document.getElementById("time").value;
    const location = document.getElementById("location").value.trim();
    const description = document.getElementById("description").value.trim();
    const color = document.getElementById("color").value;
    const date = titleInput.dataset.date || `${{currentYear}}-${{String(currentMonth+1).padStart(2,'0')}}-01`;
    if(!title || !time) {{ alert("Titel und Zeit eingeben!"); return; }}
    const events = loadEvents();
    events.push({{title, time, location, description, color, date}});
    saveEvents(events);
    generateCalendar(currentMonth, currentYear);
    titleInput.value = ""; document.getElementById("location").value="";
    document.getElementById("description").value=""; document.getElementById("color").value="#1976d2";
}}

function deleteEvent(date, idx) {{
    let events = loadEvents();
    let filtered = events.filter(e => e.date === date);
    const eventToDelete = filtered[idx];
    const index = events.findIndex(e => e===eventToDelete);
    if(index>-1) {{ events.splice(index,1); saveEvents(events); generateCalendar(currentMonth,currentYear); }}
}}

function prevMonth() {{
    currentMonth--;
    if(currentMonth<0) {{ currentMonth=11; currentYear--; }}
    generateCalendar(currentMonth,currentYear);
}}
function nextMonth() {{
    currentMonth++;
    if(currentMonth>11) {{ currentMonth=0; currentYear++; }}
    generateCalendar(currentMonth,currentYear);
}}

function showModal(ev) {{
    document.getElementById("modal-title").innerText = ev.title;
    document.getElementById("modal-time").innerText = ev.time;
    document.getElementById("modal-location").innerText = ev.location;
    document.getElementById("modal-description").innerText = ev.description;
    document.getElementById("event-modal").style.display="flex";
}}

function closeModal() {{
    document.getElementById("event-modal").style.display="none";
}}

function changeBgColor() {{
    document.body.style.background = document.getElementById("bgcolor").value;
}}

function changeTextColor() {{
    document.body.style.color = document.getElementById("textcolor").value;
}}

generateCalendar(currentMonth,currentYear);
</script>
</body>
</html>
"""

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))
        else:
            super().do_GET()

if __name__ == "__main__":
    url = f"http://0.0.0.0:{PORT}"
    print(f"{NAME} läuft auf {url}")
    webbrowser.open(f"http://127.0.0.1:{PORT}")  # öffnet lokal
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
