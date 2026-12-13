"""The demo catalogue. Every event, venue and organiser here is made up.

Two are on the day the command is run (days_ahead 0).
"""

from typing import NamedTuple


class DemoEvent(NamedTuple):
    code: str
    name: str
    venue: str
    category: str
    days_ahead: int  # from the day the command is run
    time: str  # Indian Standard Time
    price: str  # rupees
    seats: int


DEMO_EVENTS = [
    DemoEvent("CON-106", "Sunday Sundown Jazz Session", "Rooftop Commons, Hyderabad", "concert", 0, "19:00", "599", 80),
    DemoEvent("CMD-703", "Late Night Improv Comedy", "The Laughing Room, Mumbai", "comedy", 0, "21:00", "299", 40),
    DemoEvent("CON-101", "Monsoon Echoes Rock Night", "Riverside Amphitheatre, Pune", "concert", 12, "19:00", "1499", 420),
    DemoEvent("CON-102", "Midnight Ragas Classical Evening", "Heritage Courtyard, Jaipur", "concert", 19, "18:30", "899", 6),
    DemoEvent("CON-103", "Neon Skyline Electronic Night", "Dockyard Arena, Mumbai", "concert", 33, "20:00", "2499", 1800),
    DemoEvent("CON-104", "Unplugged Under the Stars", "Lakeview Lawns, Udaipur", "concert", 54, "19:30", "749.50", 150),
    DemoEvent("CON-105", "Indie Rising Showcase", "The Loft, Bengaluru", "concert", 27, "20:00", "0", 90),
    DemoEvent("CNF-201", "FutureStack Developer Summit", "Cyber Convention Centre, Hyderabad", "conference", 24, "09:00", "3499", 650),
    DemoEvent("CNF-202", "Women in Tech Leadership Forum", "Orchid Convention Hall, Bengaluru", "conference", 45, "09:30", "1999", 0),
    DemoEvent("CNF-203", "Green Cities Climate Conference", "Harbour Exhibition Centre, Chennai", "conference", 68, "10:00", "2750", 300),
    DemoEvent("CNF-204", "Founders Open Day", "Innovation Hub, Gurugram", "conference", 15, "10:30", "0", 220),
    DemoEvent("SPT-301", "City Half Marathon", "Marine Promenade, Mumbai", "sports", 40, "05:30", "999", 2500),
    DemoEvent("SPT-302", "Premier Kabaddi Showdown", "Indoor Sports Complex, Ahmedabad", "sports", 17, "19:00", "350", 3),
    DemoEvent("SPT-303", "Winter Badminton Open Finals", "Smash Arena, Hyderabad", "sports", 31, "16:00", "499", 800),
    DemoEvent("SPT-304", "Sunrise Cycling Challenge", "Hill Road Gate, Lonavala", "sports", 59, "06:00", "650", 400),
    DemoEvent("THR-401", "The Last Lantern", "Rang Manch Auditorium, Delhi", "theatre", 10, "19:00", "600", 0),
    DemoEvent("THR-402", "Shakespeare in the Garden", "Botanical Lawns, Kolkata", "theatre", 36, "17:30", "450", 180),
    DemoEvent("THR-403", "Letters Never Sent", "Studio Theatre, Pune", "theatre", 22, "19:30", "399", 4),
    DemoEvent("THR-404", "Children's Puppet Tales", "Little Stage, Mysuru", "theatre", 48, "11:00", "0", 75),
    DemoEvent("WKS-501", "Hands-on Pottery Workshop", "Clay House Studio, Bengaluru", "workshop", 8, "10:00", "1200", 5),
    DemoEvent("WKS-502", "Street Photography Workshop", "Old City Meeting Point, Hyderabad", "workshop", 29, "07:00", "1500", 20),
    DemoEvent("EXH-601", "Colours of the Coast Art Exhibition", "Seaside Gallery, Kochi", "exhibition", 14, "11:00", "0", 500),
    DemoEvent("EXH-602", "Retro Motor Exhibition", "Expo Grounds, Chandigarh", "exhibition", 63, "10:00", "299", 3000),
    DemoEvent("CMD-701", "Open Mic Comedy Night", "The Laughing Room, Mumbai", "comedy", 9, "20:30", "199", 60),
    DemoEvent("CMD-702", "Saturday Stand-up Comedy Special", "Comedy Cellar, Delhi", "comedy", 20, "21:00", "799", 2),
    DemoEvent("FST-801", "Monsoon Food Festival", "Palace Grounds, Bengaluru", "festival", 38, "12:00", "250", 5000),
    DemoEvent("FST-802", "Festival of Lanterns", "Fort Lake Park, Jodhpur", "festival", 75, "18:00", "150", 1200),
]
