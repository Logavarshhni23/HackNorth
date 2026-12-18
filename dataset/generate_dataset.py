"""
Deterministic Synthetic Civic Grievance Dataset Generator (Seed = 42).

Generates 300+ English-first synthetic petitions across 6 departments
(Water, Roads, Electricity, Sanitation, Health, Police), 4 urgency levels
(Critical, High, Medium, Low), realistic ward locations with coordinates,
intentional paraphrased/duplicate clusters, and a separate multilingual
evaluation set (Tamil, Hindi, Telugu, and code-mixed Tanglish/Hinglish).

Prevents duplicate leakage across train/val/test splits by grouping on
`cluster_id` before splitting.
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

SEED = 42
DEPARTMENTS = ["Water", "Roads", "Electricity", "Sanitation", "Health", "Police"]
URGENCIES = ["Critical", "High", "Medium", "Low"]

LOCATIONS = [
    {"location": "T. Nagar, Ward 136, Chennai", "ward": "Ward 136", "city": "Chennai", "lat": 13.0418, "lng": 80.2341},
    {"location": "Velachery, Ward 179, Chennai", "ward": "Ward 179", "city": "Chennai", "lat": 12.9815, "lng": 80.2180},
    {"location": "Adyar, Ward 175, Chennai", "ward": "Ward 175", "city": "Chennai", "lat": 13.0012, "lng": 80.2565},
    {"location": "Anna Nagar, Ward 101, Chennai", "ward": "Ward 101", "city": "Chennai", "lat": 13.0850, "lng": 80.2101},
    {"location": "Tambaram, Ward 24, Chengalpattu", "ward": "Ward 24", "city": "Chengalpattu", "lat": 12.9249, "lng": 80.1000},
    {"location": "Mylapore, Ward 125, Chennai", "ward": "Ward 125", "city": "Chennai", "lat": 13.0368, "lng": 80.2676},
    {"location": "Kodambakkam, Ward 132, Chennai", "ward": "Ward 132", "city": "Chennai", "lat": 13.0521, "lng": 80.2255},
    {"location": "Guindy, Ward 170, Chennai", "ward": "Ward 170", "city": "Chennai", "lat": 13.0067, "lng": 80.2206},
    {"location": "Perambur, Ward 69, Chennai", "ward": "Ward 69", "city": "Chennai", "lat": 13.1187, "lng": 80.2332},
    {"location": "Sholinganallur, Ward 197, Chennai", "ward": "Ward 197", "city": "Chennai", "lat": 12.9010, "lng": 80.2279},
    {"location": "Porur, Ward 151, Chennai", "ward": "Ward 151", "city": "Chennai", "lat": 13.0382, "lng": 80.1565},
    {"location": "Ambattur, Ward 82, Chennai", "ward": "Ward 82", "city": "Chennai", "lat": 13.1143, "lng": 80.1548},
]

# Rich, varied templates per department & urgency so lexical and semantic models learn real patterns
TEMPLATES: dict[str, dict[str, list[dict[str, str]]]] = {
    "Water": {
        "Critical": [
            {
                "text": "Sewage water is mixing with the drinking water pipeline in {loc}. Over 40 households are falling sick with stomach infections and foul-smelling tap water since {days} days.",
                "summary": "Sewage contamination in drinking water pipeline affecting 40+ households in {loc}.",
                "reason": "Contaminated drinking water causing active illness across multiple households.",
            },
            {
                "text": "A major underground drinking water main burst near {loc} flooding the entire street and leaving 200 families without any potable water for {days} days.",
                "summary": "Major water main burst leaving 200 families without potable water in {loc}.",
                "reason": "Complete loss of potable water supply and active street flooding from main burst.",
            },
            {
                "text": "Yellowish toxic-smelling water is coming from municipal taps in {loc}. Children have developed vomiting after drinking boiled tap water.",
                "summary": "Toxic-smelling discolored tap water causing vomiting in children in {loc}.",
                "reason": "Public health emergency due to contaminated municipal water affecting children.",
            },
            {
                "text": "Tap water in our apartment at {loc} has turned muddy and smells foul since yesterday, making drinking water unsafe.",
                "summary": "Muddy foul-smelling tap water making drinking water unsafe in {loc}.",
                "reason": "Contaminated tap water supply posing immediate household health risk.",
            },
        ],
        "High": [
            {
                "text": "No municipal water supply has been received in {loc} for the past {days} days. Elderly residents are struggling to carry water from distant tankers.",
                "summary": "Complete disruption of municipal water supply for {days} days in {loc}.",
                "reason": "Prolonged multi-day water outage impacting elderly residents.",
            },
            {
                "text": "Continuous leakage from the overhead water tank valve at {loc} is wasting thousands of liters daily and weakening the compound wall.",
                "summary": "Severe overhead water tank valve leak wasting water and damaging structure in {loc}.",
                "reason": "High-volume water wastage and structural safety risk to nearby wall.",
            },
            {
                "text": "Water pressure in {loc} has dropped to a trickle for {days} days, forcing families to buy expensive private water tankers every alternate day.",
                "summary": "Critically low water pressure forcing residents to rely on private tankers in {loc}.",
                "reason": "Sustained severe water shortage affecting daily household needs.",
            },
        ],
        "Medium": [
            {
                "text": "Irregular water supply timing in {loc} makes it difficult for working families to store water. Supply comes only at 3 AM for 20 minutes.",
                "summary": "Irregular early-morning water supply schedule causing hardship in {loc}.",
                "reason": "Inconvenient and inconsistent supply schedule without immediate health hazard.",
            },
            {
                "text": "The public handpump near the bus stop in {loc} has a broken handle and needs repair so commuters and vendors can use it.",
                "summary": "Broken public handpump handle near bus stop requiring repair in {loc}.",
                "reason": "Localized public utility malfunction with moderate daily inconvenience.",
            },
        ],
        "Low": [
            {
                "text": "Requesting installation of a new water meter connection and inspection of billing reading discrepancy for house number 14 in {loc}.",
                "summary": "Request for new water meter installation and billing inspection in {loc}.",
                "reason": "Routine administrative and metering request with no service outage.",
            },
            {
                "text": "Please schedule routine cleaning of the community sump in {loc} next month before the summer season begins.",
                "summary": "Routine preventive cleaning request for community water sump in {loc}.",
                "reason": "Preventive maintenance request with no urgent disruption.",
            },
        ],
    },
    "Roads": {
        "Critical": [
            {
                "text": "A deep 4-foot sinkhole has caved in at the main junction of {loc}. Two motorcyclists fell in last night and suffered fractures; urgent barricading and repair needed.",
                "summary": "Dangerous 4-foot road sinkhole causing motorcycle accidents at {loc} junction.",
                "reason": "Active life-safety hazard with reported injuries and collapse risk.",
            },
            {
                "text": "The culvert bridge on the school road in {loc} has partially collapsed after heavy rain. School buses cannot pass and pedestrians risk falling into the canal.",
                "summary": "Partially collapsed culvert bridge endangering school buses and pedestrians in {loc}.",
                "reason": "Structural road collapse blocking emergency and school access.",
            },
            {
                "text": "Unmarked deep trench dug for cable work in {loc} has no warning signs or lights, causing three bike crashes in the last 24 hours.",
                "summary": "Unmarked open road trench causing multiple bike crashes in {loc}.",
                "reason": "Immediate traffic accident hazard with multiple recent injuries.",
            },
        ],
        "High": [
            {
                "text": "Severe waterlogging and huge potholes on the arterial road in {loc} have stalled ambulances and office traffic for {days} days.",
                "summary": "Severe potholes and waterlogging blocking ambulances and traffic in {loc}.",
                "reason": "Major arterial road obstruction delaying emergency vehicles.",
            },
            {
                "text": "The pedestrian footpath in {loc} is completely broken with protruding iron rods, forcing elderly walkers onto busy main road lanes.",
                "summary": "Broken footpath with exposed iron rods forcing pedestrians onto busy road in {loc}.",
                "reason": "High pedestrian injury risk on high-traffic corridor.",
            },
            {
                "text": "Traffic signal at the four-road intersection in {loc} has been dead for {days} days, leading to daily near-miss collisions during peak hours.",
                "summary": "Non-functional traffic signal causing near-miss collisions at {loc} intersection.",
                "reason": "Signal failure at busy intersection creating high collision risk.",
            },
        ],
        "Medium": [
            {
                "text": "Multiple medium-sized potholes have formed along the internal residential street in {loc}, making two-wheeler riding bumpy and unsafe at night.",
                "summary": "Potholes along internal residential street needing patchwork in {loc}.",
                "reason": "Localized road surface degradation requiring scheduled repair.",
            },
            {
                "text": "Faded zebra crossing and missing speed breaker paint near the primary school gate in {loc} should be repainted.",
                "summary": "Faded zebra crossing and speed breaker markings near school in {loc}.",
                "reason": "Preventive road safety marking maintenance near school zone.",
            },
        ],
        "Low": [
            {
                "text": "Requesting a new street name signboard at the entrance of 3rd Cross Street in {loc} as delivery vehicles often miss the lane.",
                "summary": "Request for missing street name signboard at 3rd Cross Street in {loc}.",
                "reason": "Minor signage improvement request with no safety risk.",
            },
            {
                "text": "Please trim overgrown roadside bushes on the side lane of {loc} during the next routine road maintenance cycle.",
                "summary": "Routine trimming of roadside bushes requested in {loc}.",
                "reason": "Cosmetic and routine maintenance request.",
            },
        ],
    },
    "Electricity": {
        "Critical": [
            {
                "text": "A live 11kV overhead electric wire snapped and fell onto the wet street in {loc}. Sparks are flying near houses; immediate power shutoff and repair required!",
                "summary": "Live 11kV power line snapped onto wet street in {loc}, posing electrocution danger.",
                "reason": "Imminent electrocution and fire hazard from live snapped high-voltage line.",
            },
            {
                "text": "The distribution transformer near the market in {loc} caught fire and is leaking burning oil with loud explosions.",
                "summary": "Transformer fire with oil leakage and explosions near market in {loc}.",
                "reason": "Active electrical fire and explosion hazard in crowded market area.",
            },
            {
                "text": "Exposed live junction box at child height outside the government school in {loc} gave an electric shock to a stray dog this morning.",
                "summary": "Exposed live electrical junction box outside school causing shocks in {loc}.",
                "reason": "Severe electrocution risk to schoolchildren from exposed live equipment.",
            },
        ],
        "High": [
            {
                "text": "Complete power blackout in {loc} for the past {hours} hours. Patients on home oxygen concentrators and elderly residents are in distress.",
                "summary": "Prolonged {hours}-hour power blackout impacting oxygen-dependent patients in {loc}.",
                "reason": "Extended power outage threatening medically vulnerable residents.",
            },
            {
                "text": "Severe voltage fluctuations above 290V in {loc} damaged refrigerators and medical equipment in 15 homes since yesterday.",
                "summary": "Severe high-voltage fluctuations damaging appliances across 15 homes in {loc}.",
                "reason": "Dangerous voltage surge causing property damage and fire risk.",
            },
            {
                "text": "A leaning electric pole tilted at 45 degrees in {loc} could fall onto houses during tonight's wind.",
                "summary": "Severely leaning electric pole threatening to collapse onto homes in {loc}.",
                "reason": "Imminent pole collapse hazard with live overhead lines.",
            },
        ],
        "Medium": [
            {
                "text": "All 12 streetlights along the main avenue in {loc} have been non-functional for {days} days, leaving the stretch pitch dark after 7 PM.",
                "summary": "12 streetlights non-functional for {days} days on main avenue in {loc}.",
                "reason": "Public lighting outage reducing night visibility and safety.",
            },
            {
                "text": "Frequent 30-minute unscheduled power tripping occurs every afternoon in {loc} for the last week.",
                "summary": "Frequent daily unscheduled power tripping in {loc} over the past week.",
                "reason": "Recurring service instability without prolonged outage or hazard.",
            },
        ],
        "Low": [
            {
                "text": "Requesting correction of a wrong electricity meter reading on my monthly bill for consumer account in {loc}.",
                "summary": "Electricity billing meter reading correction request in {loc}.",
                "reason": "Routine billing inquiry with no power disruption.",
            },
            {
                "text": "Application to shift an unused domestic service pole by two feet during house renovation in {loc}.",
                "summary": "Request to relocate unused domestic service pole in {loc}.",
                "reason": "Scheduled non-urgent infrastructure relocation request.",
            },
        ],
    },
    "Sanitation": {
        "Critical": [
            {
                "text": "Blocked underground sewer line in {loc} has caused raw human waste to back up into ground-floor homes and flood the lane for {days} days.",
                "summary": "Raw sewage backing up into ground-floor homes from blocked sewer in {loc}.",
                "reason": "Severe biohazard with raw sewage entering residential living spaces.",
            },
            {
                "text": "Biomedical waste including used syringes and blood-stained bandages has been illegally dumped behind the playground in {loc}.",
                "summary": "Illegal biomedical waste and used syringes dumped near playground in {loc}.",
                "reason": "Acute biohazard and infectious disease risk to children.",
            },
        ],
        "High": [
            {
                "text": "Garbage has not been collected for {days} days in {loc}. Rotting waste mounds are blocking half the street and breeding mosquitoes.",
                "summary": "Uncollected garbage for {days} days creating rotting mounds and vector breeding in {loc}.",
                "reason": "Prolonged waste accumulation creating acute public hygiene and vector risk.",
            },
            {
                "text": "Overflowing storm-water drain mixed with septic discharge outside the primary health center in {loc} is emitting unbearable stench.",
                "summary": "Overflowing septic-mixed drain outside health center in {loc}.",
                "reason": "Sanitation hazard directly outside a healthcare facility.",
            },
            {
                "text": "Dead stray cattle carcass has been lying uncollected near the vegetable market in {loc} for 36 hours.",
                "summary": "Uncollected animal carcass decomposing near vegetable market in {loc}.",
                "reason": "Decomposing carcass near food market posing contamination risk.",
            },
        ],
        "Medium": [
            {
                "text": "The community dustbin at {loc} is broken and rusted, causing stray dogs to scatter garbage across the pavement every morning.",
                "summary": "Damaged community dustbin causing scattered garbage in {loc}.",
                "reason": "Localized waste containment issue needing bin replacement.",
            },
            {
                "text": "Public toilet near the bus stand in {loc} lacks running water and regular cleaning since last week.",
                "summary": "Public toilet near bus stand lacking water and cleaning in {loc}.",
                "reason": "Public facility hygiene maintenance issue.",
            },
        ],
        "Low": [
            {
                "text": "Requesting door-to-door wet and dry waste segregation awareness pamphlets and extra green bins for our apartment association in {loc}.",
                "summary": "Request for waste segregation bins and awareness pamphlets in {loc}.",
                "reason": "Proactive civic cleanliness enhancement request.",
            },
            {
                "text": "Please schedule desilting of the roadside stormwater channel in {loc} ahead of the northeast monsoon.",
                "summary": "Pre-monsoon stormwater drain desilting request in {loc}.",
                "reason": "Preventive seasonal drainage maintenance.",
            },
        ],
    },
    "Health": {
        "Critical": [
            {
                "text": "Outbreak of high fever and suspected dengue cases among 18 residents in {loc} this week; urgent fogging, blood testing camp, and medical team needed!",
                "summary": "Suspected dengue outbreak affecting 18 residents requiring urgent medical camp in {loc}.",
                "reason": "Active communicable disease cluster requiring emergency public health response.",
            },
            {
                "text": "Emergency ambulance 108 took over 55 minutes to reach a cardiac arrest patient in {loc} because the local PHC had no doctor on night duty.",
                "summary": "Critical ambulance delay and absent night-duty doctor at PHC in {loc}.",
                "reason": "Life-threatening gap in emergency medical response and staffing.",
            },
            {
                "text": "Severe food poisoning outbreak after a community event in {loc}; 25 people including children are experiencing acute dehydration.",
                "summary": "Severe food poisoning affecting 25 people with acute dehydration in {loc}.",
                "reason": "Mass casualty acute medical emergency.",
            },
        ],
        "High": [
            {
                "text": "The Primary Health Centre in {loc} has been out of essential insulin, antibiotics, and ORS packets for {days} days.",
                "summary": "Stockout of essential insulin and antibiotics at {loc} Primary Health Centre.",
                "reason": "Critical medicine shortage affecting chronic and acute patients.",
            },
            {
                "text": "Pack of aggressive unvaccinated stray dogs has bitten four pedestrians including a child in {loc} over the last 48 hours.",
                "summary": "Stray dog bites injuring four pedestrians in {loc} requiring rabies control.",
                "reason": "Active rabies and physical injury risk from multiple dog bite incidents.",
            },
            {
                "text": "Heavy mosquito breeding in stagnant construction water in {loc} has led to rising malaria cases in the ward.",
                "summary": "Mosquito breeding in stagnant water linked to rising malaria cases in {loc}.",
                "reason": "Escalating vector-borne disease risk requiring immediate larvicide action.",
            },
        ],
        "Medium": [
            {
                "text": "The maternity ward waiting area at the municipal clinic in {loc} has broken fans and inadequate seating for pregnant women.",
                "summary": "Broken fans and poor seating in maternity waiting area at {loc} clinic.",
                "reason": "Patient comfort and clinic facility maintenance issue.",
            },
            {
                "text": "Requesting weekly anti-larval fogging in {loc} as mosquito density has increased near the canal.",
                "summary": "Request for weekly mosquito fogging near canal in {loc}.",
                "reason": "Preventive vector control request.",
            },
        ],
        "Low": [
            {
                "text": "Inquiry regarding dates for the free senior citizen eye checkup and vaccination camp in {loc} next month.",
                "summary": "Inquiry about upcoming free senior citizen health camp dates in {loc}.",
                "reason": "Informational request for scheduled community health service.",
            },
            {
                "text": "Requesting correction of spelling mistake in my child's municipal birth certificate issued at {loc} health office.",
                "summary": "Correction requested for spelling error on birth certificate in {loc}.",
                "reason": "Routine administrative record correction.",
            },
        ],
    },
    "Police": {
        "Critical": [
            {
                "text": "Armed chain-snatching gang attacked two women near the railway subway in {loc} tonight; one victim is hospitalized with head injuries.",
                "summary": "Violent armed chain-snatching incident leaving woman hospitalized in {loc}.",
                "reason": "Violent crime with serious bodily injury requiring immediate police action.",
            },
            {
                "text": "Illegal late-night drunken brawls and knife threats outside the liquor shop near the girls' hostel in {loc} every night.",
                "summary": "Drunken brawls and knife threats near girls' hostel in {loc}.",
                "reason": "Imminent threat to women's safety and weapon-related violence.",
            },
            {
                "text": "Elderly couple living alone in {loc} received extortion and break-in threats from local goons; urgent police protection needed.",
                "summary": "Extortion and break-in threats against elderly couple in {loc}.",
                "reason": "Direct personal safety threat to vulnerable senior citizens.",
            },
        ],
        "High": [
            {
                "text": "Three motorcycles were stolen from the apartment parking in {loc} this week; CCTV footage shows the same masked suspects.",
                "summary": "Series of three motorcycle thefts caught on CCTV in {loc}.",
                "reason": "Active repeat property crime ring operating in the neighborhood.",
            },
            {
                "text": "Reckless drunk driving and illegal bike racing happen every night between 11 PM and 2 AM on the main road in {loc}.",
                "summary": "Nightly drunk driving and illegal bike racing endangering residents in {loc}.",
                "reason": "High-risk traffic crime threatening pedestrian and motorist lives.",
            },
            {
                "text": "Online cyber fraudsters impersonating bank officials duped a senior citizen in {loc} of Rs 85,000 today; need immediate account freeze.",
                "summary": "Cyber banking fraud of Rs 85,000 against senior citizen in {loc}.",
                "reason": "Time-sensitive financial cybercrime requiring rapid bank freeze.",
            },
        ],
        "Medium": [
            {
                "text": "Loudspeakers playing music past 11:30 PM at a commercial venue in {loc} are disturbing students and patients despite repeated requests.",
                "summary": "Late-night loudspeaker noise violation past 11:30 PM in {loc}.",
                "reason": "Recurring noise ordinance violation requiring police patrol warning.",
            },
            {
                "text": "Illegal parking of heavy commercial trucks on both sides of the narrow lane in {loc} blocks residential cars daily.",
                "summary": "Illegal heavy truck parking blocking narrow residential lane in {loc}.",
                "reason": "Traffic enforcement and parking obstruction issue.",
            },
        ],
        "Low": [
            {
                "text": "Requesting police verification status update for my passport renewal application submitted in {loc} two weeks ago.",
                "summary": "Status inquiry for passport police verification in {loc}.",
                "reason": "Routine administrative verification inquiry.",
            },
            {
                "text": "Requesting permission and traffic bandobast guidelines for a peaceful neighborhood temple procession in {loc} next month.",
                "summary": "Permission request for upcoming neighborhood procession in {loc}.",
                "reason": "Routine advance event permit inquiry.",
            },
        ],
    },
}

# Dedicated unseen templates reserved exclusively for held-out test evaluation
# (prevents template memorization between train/val and test splits).
UNSEEN_TEST_TEMPLATES: dict[str, dict[str, list[dict[str, str]]]] = {
    "Water": {
        "Critical": [
            {
                "text": "Burst asbestos water pipe in {loc} is flooding basements and contaminating household sumps with foul black runoff for {days} days.",
                "summary": "Burst water pipe flooding basements with contaminated runoff in {loc}.",
                "reason": "Contaminated water intrusion posing acute health and structural hazard.",
            },
            {
                "text": "Strong chemical odor and greenish froth appeared in corporation drinking water taps in {loc}; three residents hospitalized with acute diarrhea.",
                "summary": "Chemical-smelling frothy tap water hospitalizing residents in {loc}.",
                "reason": "Toxic drinking water contamination causing active hospitalizations.",
            },
        ],
        "High": [
            {
                "text": "Booster pumping station failure has left {loc} dry for {days} consecutive days; hospitals and senior homes are buying emergency tankers.",
                "summary": "Booster station failure leaving {loc} without water for {days} days.",
                "reason": "Multi-day water outage affecting vulnerable facilities.",
            },
            {
                "text": "Broken air-release valve on the feeder main in {loc} gushes pressurized water onto the street for {hours} hours daily while upper floors stay dry.",
                "summary": "Broken feeder main valve gushing water while starving homes in {loc}.",
                "reason": "Major pressurized water loss and severe supply disruption.",
            },
        ],
        "Medium": [
            {
                "text": "Morning municipal water supply in {loc} arrives heavily turbid for the first 15 minutes before clearing, forcing families to waste stored water.",
                "summary": "Turbid initial morning tap water flow reported in {loc}.",
                "reason": "Intermittent water quality and scheduling inconvenience.",
            },
            {
                "text": "Public drinking water kiosk near the railway gate in {loc} has a jammed tap and leaking pedestal.",
                "summary": "Jammed tap and leaking pedestal at public water kiosk in {loc}.",
                "reason": "Localized public water fixture maintenance issue.",
            },
        ],
        "Low": [
            {
                "text": "Requesting a duplicate copy of last quarter's water tax assessment receipt and meter serial verification for plot 22 in {loc}.",
                "summary": "Request for duplicate water tax receipt and meter verification in {loc}.",
                "reason": "Routine billing documentation request.",
            },
            {
                "text": "Please inspect and repaint the rusted street-corner valve chamber cover in {loc} during routine maintenance.",
                "summary": "Routine inspection and painting of valve chamber cover in {loc}.",
                "reason": "Minor preventive asset upkeep request.",
            },
        ],
    },
    "Roads": {
        "Critical": [
            {
                "text": "Road shoulder collapsed into an adjacent stormwater canal in {loc}; an auto-rickshaw slid halfway down last night with injured passengers.",
                "summary": "Collapsed road shoulder into canal injuring auto-rickshaw passengers in {loc}.",
                "reason": "Active structural road collapse with passenger injuries.",
            },
            {
                "text": "Deep unmarked excavation pit left open across the bus-bay lane in {loc} caused two scooter crashes after dusk.",
                "summary": "Deep unmarked road excavation pit causing scooter crashes in {loc}.",
                "reason": "Immediate life-safety traffic hazard with active crashes.",
            },
        ],
        "High": [
            {
                "text": "Severe monsoon waterlogging and craters near the fire station exit in {loc} have slowed emergency vehicles for {days} days.",
                "summary": "Road craters and waterlogging slowing fire station vehicles in {loc}.",
                "reason": "Emergency corridor obstruction delaying response times.",
            },
            {
                "text": "Shattered concrete slab over the pedestrian subway steps in {loc} has exposed sharp steel rebar where schoolchildren walk daily.",
                "summary": "Broken pedestrian subway steps exposing sharp steel rebar in {loc}.",
                "reason": "High injury risk to schoolchildren and commuters.",
            },
        ],
        "Medium": [
            {
                "text": "Uneven patchwork after telecom trenching in {loc} has created bumpy ridges that cause two-wheeler skids during light rain.",
                "summary": "Uneven telecom trench patchwork causing bumpy two-wheeler riding in {loc}.",
                "reason": "Moderate road surface defect needing resurfacing.",
            },
            {
                "text": "Reflective cat-eyes and lane dividers near the curve in {loc} are missing, making night turns confusing.",
                "summary": "Missing reflective lane markers at road curve in {loc}.",
                "reason": "Preventive road marking maintenance issue.",
            },
        ],
        "Low": [
            {
                "text": "Requesting installation of a convex blind-spot mirror at the T-junction exit of 2nd Avenue in {loc}.",
                "summary": "Request for blind-spot convex mirror at 2nd Avenue junction in {loc}.",
                "reason": "Minor traffic visibility enhancement request.",
            },
            {
                "text": "Please clear dried fallen palm fronds stacked on the unpaved road berm in {loc}.",
                "summary": "Routine clearing of dried palm fronds on road berm in {loc}.",
                "reason": "Non-urgent roadside housekeeping request.",
            },
        ],
    },
    "Electricity": {
        "Critical": [
            {
                "text": "Snapped high-tension service cable is dangling across the iron gate of a residence in {loc}, throwing blue sparks onto wet puddles.",
                "summary": "Snapped high-tension cable sparking on residential iron gate in {loc}.",
                "reason": "Imminent electrocution and fire emergency.",
            },
            {
                "text": "Overheated pillar box on the corner of {loc} burst into flames with thick smoke, leaving live bare busbars exposed to passersby.",
                "summary": "Electrical pillar box fire exposing live busbars to passersby in {loc}.",
                "reason": "Active electrical fire and exposed live conductor hazard.",
            },
        ],
        "High": [
            {
                "text": "Phase failure has cut electricity to 60 homes in {loc} for {hours} hours; dialysis and nebulizer users are struggling without backup.",
                "summary": "Prolonged {hours}-hour phase failure affecting medical-device users in {loc}.",
                "reason": "Extended outage endangering medically dependent residents.",
            },
            {
                "text": "Severely corroded LT pole in {loc} has cracked at the base and sways violently in gusts above live service drops.",
                "summary": "Cracked corroded electric pole swaying above live lines in {loc}.",
                "reason": "Imminent pole failure hazard with live cables.",
            },
        ],
        "Medium": [
            {
                "text": "Eight LED streetlights along the park perimeter in {loc} have remained off for {days} days, leaving evening walkers in total darkness.",
                "summary": "Eight park perimeter streetlights non-functional for {days} days in {loc}.",
                "reason": "Public lighting outage reducing night safety.",
            },
            {
                "text": "Low voltage around 160V every evening between 6 PM and 10 PM in {loc} prevents water motors and fans from running properly.",
                "summary": "Evening low-voltage drops disrupting household appliances in {loc}.",
                "reason": "Recurring power quality issue without safety hazard.",
            },
        ],
        "Low": [
            {
                "text": "Requesting name transfer on domestic electricity service connection after property registration in {loc}.",
                "summary": "Electricity service connection name transfer request in {loc}.",
                "reason": "Routine administrative account update.",
            },
            {
                "text": "Please prune tree branches lightly touching insulated service cable near house 9 in {loc} during routine maintenance.",
                "summary": "Preventive trimming of branches near insulated cable in {loc}.",
                "reason": "Preventive line clearance request.",
            },
        ],
    },
    "Sanitation": {
        "Critical": [
            {
                "text": "Choked main sewer manhole in {loc} is overflowing raw fecal sludge directly into ground-floor kitchens and the daycare courtyard.",
                "summary": "Overflowing sewer manhole flooding kitchens and daycare with raw sludge in {loc}.",
                "reason": "Severe biohazard with raw sewage in living and childcare spaces.",
            },
            {
                "text": "Sacks of discarded clinic syringes, IV tubes, and blood vials were dumped near the community well in {loc}.",
                "summary": "Hazardous medical waste and syringes dumped near community well in {loc}.",
                "reason": "Acute biohazard and infectious contamination risk.",
            },
        ],
        "High": [
            {
                "text": "Compactor trucks have skipped {loc} for {days} days; decomposing household waste blocks the school lane and breeds flies.",
                "summary": "Uncollected decomposing garbage blocking school lane for {days} days in {loc}.",
                "reason": "Prolonged waste buildup creating public hygiene hazard.",
            },
            {
                "text": "Blocked storm drain mixed with hotel grease and septic overflow outside the maternity clinic in {loc} emits suffocating stench.",
                "summary": "Septic-contaminated overflowing drain outside maternity clinic in {loc}.",
                "reason": "Sanitation hazard immediately outside healthcare clinic.",
            },
        ],
        "Medium": [
            {
                "text": "Overflowing roadside litter bins in {loc} have rusted bottoms, spilling wet waste across the bus shelter.",
                "summary": "Rusted roadside litter bins spilling waste at bus shelter in {loc}.",
                "reason": "Localized bin replacement and cleanup issue.",
            },
            {
                "text": "Community toilet block near the fish market in {loc} has broken tap valves and needs twice-daily cleaning.",
                "summary": "Community toilet near fish market needing valve repair and cleaning in {loc}.",
                "reason": "Public sanitation facility upkeep issue.",
            },
        ],
        "Low": [
            {
                "text": "Requesting two additional blue dry-waste bins for our senior citizens club lane in {loc}.",
                "summary": "Request for extra dry-waste recycling bins in {loc}.",
                "reason": "Proactive waste segregation support request.",
            },
            {
                "text": "Please include our cross street stormwater grate in the pre-monsoon silt clearance schedule for {loc}.",
                "summary": "Pre-monsoon stormwater grate silt clearance request in {loc}.",
                "reason": "Routine seasonal preventive maintenance.",
            },
        ],
    },
    "Health": {
        "Critical": [
            {
                "text": "Rapid cluster of 22 high-fever and platelet-drop dengue cases emerged in {loc} this week; emergency fogging and fever camp urgently needed.",
                "summary": "Cluster of 22 suspected dengue cases requiring emergency camp in {loc}.",
                "reason": "Active communicable disease cluster demanding urgent response.",
            },
            {
                "text": "Over 30 wedding guests in {loc} collapsed with severe vomiting and acute dehydration after suspected contaminated catering; ambulances overwhelmed.",
                "summary": "Mass food poisoning affecting 30+ guests with dehydration in {loc}.",
                "reason": "Mass acute medical emergency.",
            },
        ],
        "High": [
            {
                "text": "Urban health clinic in {loc} ran out of anti-rabies vaccine, pediatric antibiotics, and ORS sachets for {days} days.",
                "summary": "Shortage of anti-rabies vaccine and pediatric medicines at {loc} clinic.",
                "reason": "Essential medication stockout affecting patient treatment.",
            },
            {
                "text": "Aggressive stray dog pack bit five morning walkers near the temple tank in {loc} over the last two days.",
                "summary": "Stray dog pack injuring five morning walkers in {loc}.",
                "reason": "Active rabies and public injury threat.",
            },
        ],
        "Medium": [
            {
                "text": "Immunization waiting hall at the {loc} dispensary has non-working ceiling fans and leaking roof tiles.",
                "summary": "Broken ceiling fans and roof leak in {loc} dispensary waiting hall.",
                "reason": "Clinic infrastructure maintenance issue.",
            },
            {
                "text": "Requesting larvicide spraying in open storm channels behind {loc} due to rising evening mosquito swarms.",
                "summary": "Request for larvicide spraying against mosquito swarms in {loc}.",
                "reason": "Preventive vector control request.",
            },
        ],
        "Low": [
            {
                "text": "Inquiry about timings for the monthly diabetes screening and blood pressure checkup camp in {loc}.",
                "summary": "Timing inquiry for monthly diabetes screening camp in {loc}.",
                "reason": "Routine health camp information request.",
            },
            {
                "text": "Requesting correction of parent initials on municipal birth certificate issued from {loc} zonal office.",
                "summary": "Correction of parent initials on birth certificate in {loc}.",
                "reason": "Routine vital-records administrative correction.",
            },
        ],
    },
    "Police": {
        "Critical": [
            {
                "text": "Armed robbers on a motorcycle threatened commuters with a machete near {loc} flyover tonight and injured a shopkeeper.",
                "summary": "Armed motorcycle robbery with weapon injury near {loc} flyover.",
                "reason": "Violent armed crime with active injury requiring immediate response.",
            },
            {
                "text": "Intoxicated group brandished knives and shattered car windshields outside the women's working hostel in {loc} at midnight.",
                "summary": "Armed drunken vandalism and threats outside women's hostel in {loc}.",
                "reason": "Weapon-involved violence threatening women's safety.",
            },
        ],
        "High": [
            {
                "text": "Four two-wheelers were stolen over {days} nights from locked compound gates in {loc}; residents captured suspects on CCTV.",
                "summary": "Four two-wheeler thefts captured on CCTV across {days} nights in {loc}.",
                "reason": "Active repeat vehicle theft gang in neighborhood.",
            },
            {
                "text": "Senior citizen in {loc} lost Rs 1.2 lakh to fake KYC bank callers today; urgent cybercrime freeze and FIR required.",
                "summary": "Cyber KYC fraud of Rs 1.2 lakh against senior citizen in {loc}.",
                "reason": "Time-critical financial cybercrime requiring immediate freeze.",
            },
        ],
        "Medium": [
            {
                "text": "Unlicensed DJ speakers blaring past midnight at a banquet hall in {loc} violate noise limits and keep patients awake.",
                "summary": "Midnight DJ loudspeaker noise violation at banquet hall in {loc}.",
                "reason": "Recurring late-night noise ordinance violation.",
            },
            {
                "text": "Abandoned cargo vans parked along both sides of the school approach road in {loc} block traffic every morning.",
                "summary": "Abandoned cargo vans blocking school approach road in {loc}.",
                "reason": "Traffic parking obstruction needing enforcement.",
            },
        ],
        "Low": [
            {
                "text": "Checking status of police clearance certificate application for overseas employment submitted in {loc} last week.",
                "summary": "Status check for police clearance certificate application in {loc}.",
                "reason": "Routine administrative clearance inquiry.",
            },
            {
                "text": "Requesting bandobast permission for a peaceful charity walkathon along the beach road stretch in {loc} next Sunday.",
                "summary": "Bandobast permission request for charity walkathon in {loc}.",
                "reason": "Routine advance public event permit inquiry.",
            },
        ],
    },
}

# Paraphrase clusters for genuine semantic duplicate testing (not just word-for-word copies!)
DUPLICATE_CLUSTERS: list[dict[str, Any]] = [
    {
        "cluster_id": "DUP-WATER-01",
        "department": "Water",
        "urgency": "Critical",
        "loc_idx": 0,
        "variants": [
            "Sewage water is mixing with the drinking water pipeline in T. Nagar, Ward 136, Chennai. People are getting sick from foul-smelling tap water.",
            "Foul-smelling brown tap water contaminated with drain sewage is coming into homes in T. Nagar Ward 136. Residents are suffering from stomach infections.",
            "Drinking water taps in T. Nagar, Ward 136, Chennai are supplying dirty sewage-mixed water for the last three days.",
        ],
        "summary": "Sewage contamination in drinking water supply in T. Nagar, Ward 136.",
        "reason": "Contaminated drinking water causing illness in multiple households.",
    },
    {
        "cluster_id": "DUP-ROADS-01",
        "department": "Roads",
        "urgency": "Critical",
        "loc_idx": 1,
        "variants": [
            "A huge deep sinkhole has opened up at the main Velachery, Ward 179, Chennai junction and two bikers fell in last night.",
            "Road caved in creating a dangerous 4-foot pit near Velachery Ward 179 signal. Two-wheelers are crashing into it after dark.",
            "Urgent repair needed for collapsed road crater at Velachery, Ward 179, Chennai where a motorcyclist was injured yesterday.",
        ],
        "summary": "Dangerous road sinkhole causing motorcycle crashes at Velachery Ward 179.",
        "reason": "Active life-safety road collapse with reported injuries.",
    },
    {
        "cluster_id": "DUP-ELEC-01",
        "department": "Electricity",
        "urgency": "Critical",
        "loc_idx": 2,
        "variants": [
            "Live high-voltage electric wire snapped and fell on the wet road in Adyar, Ward 175, Chennai with sparks flying.",
            "Broken overhead power cable is lying on the flooded street in Adyar Ward 175, creating extreme electrocution danger.",
            "Electricity pole wire tore off near Adyar, Ward 175, Chennai and is sparking on the pavement; please cut power immediately.",
        ],
        "summary": "Snapped live overhead electric wire sparking on street in Adyar Ward 175.",
        "reason": "Imminent electrocution and fire hazard from live snapped wire.",
    },
    {
        "cluster_id": "DUP-SANI-01",
        "department": "Sanitation",
        "urgency": "High",
        "loc_idx": 3,
        "variants": [
            "Garbage collection vans have not visited Anna Nagar, Ward 101, Chennai for 6 days and rotting trash is piling up on the street.",
            "Huge mounds of uncollected municipal waste are stinking and breeding mosquitoes in Anna Nagar Ward 101 for almost a week.",
            "Sanitation workers have skipped Anna Nagar, Ward 101, Chennai for six consecutive days leaving overflowing garbage bins everywhere.",
        ],
        "summary": "Uncollected garbage piling up for 6 days in Anna Nagar Ward 101.",
        "reason": "Prolonged waste accumulation creating hygiene and vector hazard.",
    },
    {
        "cluster_id": "DUP-HLTH-01",
        "department": "Health",
        "urgency": "Critical",
        "loc_idx": 4,
        "variants": [
            "Multiple dengue fever cases reported in Tambaram, Ward 24, Chengalpattu this week; immediate mosquito fogging and medical camp needed.",
            "Over 15 residents in Tambaram Ward 24 are down with high fever suspected to be dengue. Please send health officials and fogging teams.",
            "Dengue outbreak spreading rapidly in Tambaram, Ward 24, Chengalpattu; urgent vector control and blood testing required.",
        ],
        "summary": "Suspected dengue outbreak affecting residents in Tambaram Ward 24.",
        "reason": "Active communicable disease cluster requiring emergency public health response.",
    },
    {
        "cluster_id": "DUP-POL-01",
        "department": "Police",
        "urgency": "High",
        "loc_idx": 5,
        "variants": [
            "Illegal bike racing and drunk driving happen every night after 11 PM on the main road in Mylapore, Ward 125, Chennai.",
            "Rashly driven motorcycles racing at midnight in Mylapore Ward 125 are endangering pedestrians; need night police patrolling.",
            "Youths on modified bikes are doing dangerous night stunts and drunk driving in Mylapore, Ward 125, Chennai.",
        ],
        "summary": "Nightly illegal bike racing and drunk driving in Mylapore Ward 125.",
        "reason": "High-risk traffic crime threatening pedestrian and motorist safety.",
    },
    {
        "cluster_id": "DUP-ELEC-02",
        "department": "Electricity",
        "urgency": "Medium",
        "loc_idx": 6,
        "variants": [
            "Streetlights along the main road in Kodambakkam, Ward 132, Chennai have not been working for 5 days, making it pitch dark.",
            "Entire stretch of street lamps in Kodambakkam Ward 132 is off after sunset for nearly a week.",
        ],
        "summary": "Non-functional streetlights leaving Kodambakkam Ward 132 dark at night.",
        "reason": "Public lighting outage reducing night visibility and safety.",
    },
    {
        "cluster_id": "DUP-WATER-02",
        "department": "Water",
        "urgency": "High",
        "loc_idx": 7,
        "variants": [
            "No drinking water supply in Guindy, Ward 170, Chennai for four days; families are forced to buy water tankers.",
            "Municipal water taps in Guindy Ward 170 have been completely dry since Monday, causing severe hardship.",
        ],
        "summary": "Four-day municipal water supply outage in Guindy Ward 170.",
        "reason": "Prolonged multi-day water outage impacting households.",
    },
    {
        "cluster_id": "DUP-ROADS-02",
        "department": "Roads",
        "urgency": "High",
        "loc_idx": 8,
        "variants": [
            "Traffic signal at the main junction in Perambur, Ward 69, Chennai has been dead for 4 days causing daily near-miss crashes.",
            "Non-functional four-way traffic lights in Perambur Ward 69 have created peak-hour chaos and near collisions since Monday.",
            "Signal lights stopped working at Perambur, Ward 69, Chennai intersection for four days; urgent repair needed before a major accident.",
        ],
        "summary": "Dead traffic signal causing peak-hour near-misses at Perambur Ward 69.",
        "reason": "Signal failure at busy junction creating high collision risk.",
    },
    {
        "cluster_id": "DUP-SANI-02",
        "department": "Sanitation",
        "urgency": "Critical",
        "loc_idx": 9,
        "variants": [
            "Blocked underground sewer line in Sholinganallur, Ward 197, Chennai is flooding ground-floor homes with raw sewage.",
            "Raw human waste from a choked sewer manhole is backing up into houses in Sholinganallur Ward 197 since yesterday.",
            "Overflowing sewage line in Sholinganallur, Ward 197, Chennai has filled residential rooms with foul human waste.",
        ],
        "summary": "Raw sewage backing up into ground-floor homes in Sholinganallur Ward 197.",
        "reason": "Severe biohazard with raw sewage entering living spaces.",
    },
    {
        "cluster_id": "DUP-HLTH-02",
        "department": "Health",
        "urgency": "High",
        "loc_idx": 10,
        "variants": [
            "Primary Health Centre in Porur, Ward 151, Chennai has zero stock of insulin, antibiotics, and ORS packets for 5 days.",
            "Essential medicines including insulin and ORS have been out of stock at Porur Ward 151 clinic for nearly a week.",
            "Patients at Porur, Ward 151, Chennai PHC are being turned away because insulin and antibiotics are unavailable.",
        ],
        "summary": "Essential medicine stockout at Porur Ward 151 Primary Health Centre.",
        "reason": "Critical medicine shortage impacting patient care.",
    },
    {
        "cluster_id": "DUP-POL-02",
        "department": "Police",
        "urgency": "Critical",
        "loc_idx": 11,
        "variants": [
            "Armed chain snatchers attacked two women near Ambattur, Ward 82, Chennai subway tonight leaving one hospitalized.",
            "Two women were assaulted by knife-wielding chain snatchers at Ambattur Ward 82 railway subway; one victim has head injuries.",
            "Violent chain-snatching gang injured a commuter near Ambattur, Ward 82, Chennai subway this evening.",
        ],
        "summary": "Violent armed chain-snatching leaving victim hospitalized in Ambattur Ward 82.",
        "reason": "Violent crime with serious injury requiring immediate police response.",
    },
    {
        "cluster_id": "DUP-ROADS-03",
        "department": "Roads",
        "urgency": "Medium",
        "loc_idx": 0,
        "variants": [
            "Multiple potholes on internal residential street in T. Nagar, Ward 136, Chennai make two-wheeler riding unsafe at night.",
            "Damaged patchy asphalt with recurring potholes along the side street in T. Nagar Ward 136 needs resurfacing.",
        ],
        "summary": "Potholes along residential side street needing patchwork in T. Nagar Ward 136.",
        "reason": "Localized road surface degradation requiring scheduled repair.",
    },
    {
        "cluster_id": "DUP-ELEC-03",
        "department": "Electricity",
        "urgency": "High",
        "loc_idx": 1,
        "variants": [
            "Extreme high-voltage surge above 290V in Velachery, Ward 179, Chennai fried appliances in 15 houses.",
            "Severe voltage fluctuations in Velachery Ward 179 damaged refrigerators and medical equipment across our street.",
        ],
        "summary": "Severe high-voltage fluctuations damaging appliances in Velachery Ward 179.",
        "reason": "Dangerous voltage surge causing property damage and fire risk.",
    },
    {
        "cluster_id": "DUP-WATER-03",
        "department": "Water",
        "urgency": "Medium",
        "loc_idx": 2,
        "variants": [
            "Municipal water supply in Adyar, Ward 175, Chennai arrives only at 3 AM for 20 minutes on irregular days.",
            "Erratic early-morning tap water timings in Adyar Ward 175 make it impossible for working families to store water.",
        ],
        "summary": "Irregular early-morning water supply schedule in Adyar Ward 175.",
        "reason": "Inconsistent supply schedule without immediate health hazard.",
    },
    {
        "cluster_id": "DUP-SANI-03",
        "department": "Sanitation",
        "urgency": "High",
        "loc_idx": 3,
        "variants": [
            "Overflowing stormwater drain mixed with septic waste outside Anna Nagar, Ward 101, Chennai health clinic smells unbearable.",
            "Septic-contaminated drain overflowing right outside Anna Nagar Ward 101 primary health center needs urgent desilting.",
        ],
        "summary": "Overflowing septic-mixed drain outside Anna Nagar Ward 101 health clinic.",
        "reason": "Sanitation hazard directly outside healthcare facility.",
    },
]

# Multilingual + code-mixed test cases (Tamil, Hindi, Telugu, Tanglish, Hinglish)
MULTILINGUAL_PETITIONS: list[dict[str, Any]] = [
    # Tamil
    {
        "text": "எங்கள் பகுதியில் குடிநீர் குழாயில் கழிவுநீர் கலந்து வருகிறது. உடனடியாக சரிசெய்யவும்.",
        "language": "ta",
        "department": "Water",
        "urgency": "Critical",
        "loc_idx": 0,
        "summary": "Sewage mixing with drinking water pipeline in T. Nagar (Tamil petition).",
        "reason": "Contaminated drinking water poses immediate health risk.",
    },
    {
        "text": "சாலையில் பெரிய பள்ளம் உள்ளதால் இரவில் இருசக்கர வாகன ஓட்டிகள் விபத்தில் சிக்குகின்றனர்.",
        "language": "ta",
        "department": "Roads",
        "urgency": "Critical",
        "loc_idx": 1,
        "summary": "Large road pothole causing night two-wheeler accidents in Velachery (Tamil petition).",
        "reason": "Active road accident hazard causing crashes.",
    },
    {
        "text": "கடந்த மூன்று நாட்களாக எங்கள் தெருவில் மின்சாரம் இல்லை. முதியவர்கள் மிகவும் சிரமப்படுகின்றனர்.",
        "language": "ta",
        "department": "Electricity",
        "urgency": "High",
        "loc_idx": 2,
        "summary": "Three-day power outage causing distress to elderly in Adyar (Tamil petition).",
        "reason": "Extended multi-day electricity outage affecting vulnerable residents.",
    },
    {
        "text": "தெருவில் குப்பைகள் அகற்றப்படாமல் துர்நாற்றம் வீசுகிறது மற்றும் கொசுத் தொல்லை அதிகமாக உள்ளது.",
        "language": "ta",
        "department": "Sanitation",
        "urgency": "High",
        "loc_idx": 3,
        "summary": "Uncollected garbage causing foul smell and mosquito breeding in Anna Nagar (Tamil petition).",
        "reason": "Accumulated garbage creating sanitation and vector hazard.",
    },
    {
        "text": "அரசு ஆரம்ப சுகாதார நிலையத்தில் டெங்கு காய்ச்சல் பரிசோதனை மற்றும் மருந்துகள் இல்லை.",
        "language": "ta",
        "department": "Health",
        "urgency": "High",
        "loc_idx": 4,
        "summary": "Lack of dengue testing and medicines at Primary Health Centre in Tambaram (Tamil petition).",
        "reason": "Shortage of essential medical testing and medicines.",
    },
    {
        "text": "இரவு நேரத்தில் நகை பறிப்பு சம்பவங்கள் அதிகரித்துள்ளதால் காவல்துறை ரோந்து பணியை அதிகரிக்க வேண்டும்.",
        "language": "ta",
        "department": "Police",
        "urgency": "High",
        "loc_idx": 5,
        "summary": "Rising night chain-snatching incidents requiring increased police patrol in Mylapore (Tamil petition).",
        "reason": "Repeated street crime threatening citizen safety.",
    },
    # Hindi
    {
        "text": "हमारे मोहल्ले में पीने के पानी की पाइपलाइन में गंदा नाले का पानी मिल रहा है, बच्चे बीमार हो रहे हैं।",
        "language": "hi",
        "department": "Water",
        "urgency": "Critical",
        "loc_idx": 6,
        "summary": "Drainage water mixing with drinking water pipeline making children sick (Hindi petition).",
        "reason": "Contaminated drinking water causing illness in children.",
    },
    {
        "text": "मुख्य सड़क पर बड़ा गड्ढा और जलभराव है, जिससे एम्बुलेंस और वाहन फंस रहे हैं।",
        "language": "hi",
        "department": "Roads",
        "urgency": "High",
        "loc_idx": 7,
        "summary": "Large pothole and waterlogging blocking ambulances on main road (Hindi petition).",
        "reason": "Arterial road obstruction delaying emergency vehicles.",
    },
    {
        "text": "बिजली का तार टूटकर सड़क पर गिर गया है और चिंगारियां निकल रही हैं, तुरंत बिजली काटें।",
        "language": "hi",
        "department": "Electricity",
        "urgency": "Critical",
        "loc_idx": 8,
        "summary": "Snapped electric wire sparking on the road requiring immediate shutoff (Hindi petition).",
        "reason": "Imminent electrocution and fire hazard from live snapped wire.",
    },
    {
        "text": "पिछले पांच दिनों से कचरा गाड़ी नहीं आई है और गली में बदबू फैल रही है।",
        "language": "hi",
        "department": "Sanitation",
        "urgency": "High",
        "loc_idx": 9,
        "summary": "Garbage truck absent for five days causing foul smell in lane (Hindi petition).",
        "reason": "Prolonged uncollected garbage creating hygiene hazard.",
    },
    {
        "text": "मोहल्ले में डेंगू बुखार फैल रहा है, कृपया तुरंत फॉगिंग और मेडिकल कैंप लगाएं।",
        "language": "hi",
        "department": "Health",
        "urgency": "Critical",
        "loc_idx": 10,
        "summary": "Dengue fever spreading in neighborhood needing urgent fogging and medical camp (Hindi petition).",
        "reason": "Active communicable disease outbreak requiring urgent response.",
    },
    {
        "text": "रात में शराब पीकर लोग झगड़ा और चाकू से धमकी दे रहे हैं, पुलिस गश्त बढ़ाएं।",
        "language": "hi",
        "department": "Police",
        "urgency": "Critical",
        "loc_idx": 11,
        "summary": "Drunken brawls and knife threats at night requiring police patrol (Hindi petition).",
        "reason": "Weapon-related violence and imminent threat to public safety.",
    },
    # Telugu
    {
        "text": "మా వీధిలో తాగునీటి పైపులో మురుగునీరు కలుస్తోంది, వెంటనే మరమ్మతు చేయండి.",
        "language": "te",
        "department": "Water",
        "urgency": "Critical",
        "loc_idx": 0,
        "summary": "Sewage mixing into drinking water pipe on street needing immediate repair (Telugu petition).",
        "reason": "Contaminated drinking water poses immediate health risk.",
    },
    {
        "text": "రోడ్డుపై పెద్ద గుంతలు ఉండటంతో వాహనాలు ప్రమాదాలకు గురవుతున్నాయి.",
        "language": "te",
        "department": "Roads",
        "urgency": "High",
        "loc_idx": 1,
        "summary": "Large road potholes causing vehicle accidents (Telugu petition).",
        "reason": "High traffic accident risk due to severe potholes.",
    },
    {
        "text": "విద్యుత్ స్తంభం వైర్లు తెగి రోడ్డుపై పడ్డాయి, వెంటనే కరెంట్ ఆపివేయండి.",
        "language": "te",
        "department": "Electricity",
        "urgency": "Critical",
        "loc_idx": 2,
        "summary": "Electric pole wires snapped onto road requiring immediate power shutoff (Telugu petition).",
        "reason": "Imminent electrocution hazard from live fallen wires.",
    },
    {
        "text": "నాలుగు రోజులుగా చెత్త ఎత్తకపోవడంతో వీధి అంతా దుర్వాసన వస్తోంది.",
        "language": "te",
        "department": "Sanitation",
        "urgency": "High",
        "loc_idx": 3,
        "summary": "Garbage uncollected for four days causing foul odor across street (Telugu petition).",
        "reason": "Prolonged waste accumulation creating sanitation hazard.",
    },
    {
        "text": "ఆసుపత్రిలో మందులు లేక రోగులు ఇబ్బంది పడుతున్నారు, వెంటనే సరఫరా చేయండి.",
        "language": "te",
        "department": "Health",
        "urgency": "High",
        "loc_idx": 4,
        "summary": "Medicine shortage at hospital causing distress to patients (Telugu petition).",
        "reason": "Essential medicine stockout affecting patient care.",
    },
    {
        "text": "రాత్రి వేళల్లో దొంగతనాలు ఎక్కువయ్యాయి, పోలీసు పెట్రోలింగ్ పెంచండి.",
        "language": "te",
        "department": "Police",
        "urgency": "High",
        "loc_idx": 5,
        "summary": "Increasing night thefts requiring enhanced police patrolling (Telugu petition).",
        "reason": "Rising night crime threatening neighborhood security.",
    },
    # Code-mixed (Tanglish / Hinglish)
    {
        "text": "T. Nagar street la 4 days ah water varala, drinking water romba problem ah irukku.",
        "language": "mixed-ta-en",
        "department": "Water",
        "urgency": "High",
        "loc_idx": 0,
        "summary": "Four-day drinking water outage in T. Nagar street (Tanglish petition).",
        "reason": "Prolonged multi-day water supply disruption.",
    },
    {
        "text": "Velachery main road la streetlight work aagala, night la romba dark ah irukku and potholes vera.",
        "language": "mixed-ta-en",
        "department": "Electricity",
        "urgency": "Medium",
        "loc_idx": 1,
        "summary": "Non-functional streetlights on Velachery main road at night (Tanglish petition).",
        "reason": "Public lighting outage reducing night visibility.",
    },
    {
        "text": "Adyar road pe bahut bada pothole hai aur traffic jam ho raha hai subah se.",
        "language": "mixed-hi-en",
        "department": "Roads",
        "urgency": "High",
        "loc_idx": 2,
        "summary": "Large pothole causing severe traffic jam on Adyar road (Hinglish petition).",
        "reason": "Major road obstruction impacting traffic flow.",
    },
    {
        "text": "Anna Nagar mein garbage pickup 5 din se nahi aaya, bahut smell aa raha hai.",
        "language": "mixed-hi-en",
        "department": "Sanitation",
        "urgency": "High",
        "loc_idx": 3,
        "summary": "Garbage pickup missed for 5 days causing foul smell in Anna Nagar (Hinglish petition).",
        "reason": "Prolonged uncollected garbage creating hygiene issue.",
    },
    # Additional Tamil, Hindi, Telugu, and code-mixed evaluation petitions
    {
        "text": "எங்கள் தெருவில் குடிநீர் குழாய் உடைந்து இரண்டு நாட்களாக தண்ணீர் வீணாகிறது, உடனே சரிசெய்யவும்.",
        "language": "ta",
        "department": "Water",
        "urgency": "High",
        "loc_idx": 6,
        "summary": "Broken drinking water pipe wasting water for two days in Kodambakkam (Tamil petition).",
        "reason": "Sustained water pipeline leak disrupting supply.",
    },
    {
        "text": "மின்கம்பத்தில் இருந்து உயரழுத்த கம்பி அறுந்து சாலையில் விழுந்து தீப்பொறி வருகிறது.",
        "language": "ta",
        "department": "Electricity",
        "urgency": "Critical",
        "loc_idx": 7,
        "summary": "Snapped high-voltage electric wire sparking on road in Guindy (Tamil petition).",
        "reason": "Imminent electrocution and fire hazard from live snapped wire.",
    },
    {
        "text": "மழைநீர் வடிகாலில் கழிவுநீர் கலந்து வீடுகளுக்குள் புகுந்துவிட்டது, உடனே சுத்தம் செய்யவும்.",
        "language": "ta",
        "department": "Sanitation",
        "urgency": "Critical",
        "loc_idx": 8,
        "summary": "Sewage-mixed drain overflowing into homes in Perambur (Tamil petition).",
        "reason": "Raw sewage intrusion posing severe biohazard.",
    },
    {
        "text": "தெருநாய்கள் கடித்து மூன்று குழந்தைகள் மருத்துவமனையில் அனுமதிக்கப்பட்டுள்ளனர்.",
        "language": "ta",
        "department": "Health",
        "urgency": "High",
        "loc_idx": 9,
        "summary": "Three children hospitalized after stray dog bites in Sholinganallur (Tamil petition).",
        "reason": "Active rabies and injury risk to children.",
    },
    {
        "text": "பள்ளி அருகே சாலைப் பள்ளத்தில் தினமும் வாகனங்கள் விபத்தில் சிக்குகின்றன.",
        "language": "ta",
        "department": "Roads",
        "urgency": "Critical",
        "loc_idx": 10,
        "summary": "Daily vehicle accidents due to road pit near school in Porur (Tamil petition).",
        "reason": "Active road accident hazard near school zone.",
    },
    {
        "text": "இரவில் மதுபோதையில் ரவுடிகள் மிரட்டுவதால் காவல்துறை நடவடிக்கை எடுக்க வேண்டும்.",
        "language": "ta",
        "department": "Police",
        "urgency": "Critical",
        "loc_idx": 11,
        "summary": "Nighttime threats by intoxicated miscreants needing police action in Ambattur (Tamil petition).",
        "reason": "Direct personal safety threat requiring police intervention.",
    },
    {
        "text": "हमारे वार्ड में चार दिनों से नल में पानी नहीं आ रहा है, बुजुर्ग बहुत परेशान हैं।",
        "language": "hi",
        "department": "Water",
        "urgency": "High",
        "loc_idx": 0,
        "summary": "No tap water for four days causing distress to elderly in T. Nagar (Hindi petition).",
        "reason": "Prolonged multi-day water outage affecting vulnerable residents.",
    },
    {
        "text": "स्कूल के सामने सड़क का पुल धंस गया है और बच्चों की बसें नहीं निकल पा रही हैं।",
        "language": "hi",
        "department": "Roads",
        "urgency": "Critical",
        "loc_idx": 1,
        "summary": "Collapsed road culvert near school blocking buses in Velachery (Hindi petition).",
        "reason": "Structural road collapse endangering school transport.",
    },
    {
        "text": "पिछले चार दिनों से मुख्य सड़क की सारी स्ट्रीट लाइटें बंद हैं और अंधेरा रहता है।",
        "language": "hi",
        "department": "Electricity",
        "urgency": "Medium",
        "loc_idx": 2,
        "summary": "Main road streetlights off for four days causing darkness in Adyar (Hindi petition).",
        "reason": "Public lighting outage reducing night visibility.",
    },
    {
        "text": "खेल मैदान के पीछे अस्पताल का कचरा और इस्तेमाल की हुई सुइयां फेंकी गई हैं।",
        "language": "hi",
        "department": "Sanitation",
        "urgency": "Critical",
        "loc_idx": 3,
        "summary": "Medical waste and used syringes dumped behind playground in Anna Nagar (Hindi petition).",
        "reason": "Acute biohazard risk to children near playground.",
    },
    {
        "text": "प्राथमिक स्वास्थ्य केंद्र में इंसुलिन और जरूरी दवाइयां पांच दिनों से खत्म हैं।",
        "language": "hi",
        "department": "Health",
        "urgency": "High",
        "loc_idx": 4,
        "summary": "Insulin and essential medicines out of stock for five days at clinic in Tambaram (Hindi petition).",
        "reason": "Essential medicine stockout impacting patients.",
    },
    {
        "text": "पार्किंग से तीन मोटरसाइकिल चोरी हो गई हैं, पुलिस गश्त और सीसीटीवी जांच करें।",
        "language": "hi",
        "department": "Police",
        "urgency": "High",
        "loc_idx": 5,
        "summary": "Three motorcycles stolen from parking needing police patrol in Mylapore (Hindi petition).",
        "reason": "Repeat property crime in residential area.",
    },
    {
        "text": "మా ప్రాంతంలో నాలుగు రోజులుగా మున్సిపల్ నీటి సరఫరా పూర్తిగా నిలిచిపోయింది.",
        "language": "te",
        "department": "Water",
        "urgency": "High",
        "loc_idx": 6,
        "summary": "Municipal water supply stopped for four days in Kodambakkam (Telugu petition).",
        "reason": "Prolonged multi-day water supply outage.",
    },
    {
        "text": "ప్రధాన కూడలిలో ట్రాఫిక్ సిగ్నల్ పనిచేయక ప్రమాదాలు జరుగుతున్నాయి.",
        "language": "te",
        "department": "Roads",
        "urgency": "High",
        "loc_idx": 7,
        "summary": "Non-functional traffic signal causing accidents at Guindy junction (Telugu petition).",
        "reason": "Signal failure creating high collision risk.",
    },
    {
        "text": "ట్రాన్స్ఫార్మర్ నుండి మంటలు మరియు నూనె లీక్ అవుతోంది, వెంటనే చర్య తీసుకోండి.",
        "language": "te",
        "department": "Electricity",
        "urgency": "Critical",
        "loc_idx": 8,
        "summary": "Transformer fire and oil leak requiring urgent action in Perambur (Telugu petition).",
        "reason": "Active electrical fire and explosion hazard.",
    },
    {
        "text": "డ్రైనేజీ నీరు పొంగి ఇళ్లలోకి వస్తోంది, వెంటనే శుభ్రం చేయించండి.",
        "language": "te",
        "department": "Sanitation",
        "urgency": "Critical",
        "loc_idx": 9,
        "summary": "Overflowing drainage sewage entering homes in Sholinganallur (Telugu petition).",
        "reason": "Severe biohazard with sewage entering residences.",
    },
    {
        "text": "వార్డులో డెంగ్యూ జ్వరం కేసులు పెరుగుతున్నాయి, తక్షణమే ఫాగింగ్ చేయండి.",
        "language": "te",
        "department": "Health",
        "urgency": "Critical",
        "loc_idx": 10,
        "summary": "Rising dengue fever cases requiring immediate fogging in Porur (Telugu petition).",
        "reason": "Active communicable disease cluster requiring urgent vector control.",
    },
    {
        "text": "రాత్రివేళల్లో బైక్ రేసింగ్ మరియు మద్యం తాగి గొడవలు జరుగుతున్నాయి.",
        "language": "te",
        "department": "Police",
        "urgency": "High",
        "loc_idx": 11,
        "summary": "Nighttime bike racing and drunken brawls in Ambattur (Telugu petition).",
        "reason": "High-risk traffic and public safety disturbance.",
    },
    {
        "text": "Guindy junction la huge sinkhole irukku, bikes skid aaguthu night la.",
        "language": "mixed-ta-en",
        "department": "Roads",
        "urgency": "Critical",
        "loc_idx": 7,
        "summary": "Dangerous sinkhole causing night bike skids at Guindy junction (Tanglish petition).",
        "reason": "Active road collapse hazard causing traffic accidents.",
    },
    {
        "text": "Perambur clinic la dengue fever testing and medicine stock illa, romba crowd irukku.",
        "language": "mixed-ta-en",
        "department": "Health",
        "urgency": "High",
        "loc_idx": 8,
        "summary": "Medicine and dengue test shortage at Perambur clinic (Tanglish petition).",
        "reason": "Essential medical supply shortage at clinic.",
    },
    {
        "text": "Mylapore street pe 18 hours se bijli nahi hai, elderly aur patients ko problem ho raha hai.",
        "language": "mixed-hi-en",
        "department": "Electricity",
        "urgency": "High",
        "loc_idx": 5,
        "summary": "18-hour power blackout distressing elderly and patients in Mylapore (Hinglish petition).",
        "reason": "Extended power outage affecting vulnerable residents.",
    },
    {
        "text": "Tambaram station ke paas raat mein bike snatching aur knife threats badh gaye hain.",
        "language": "mixed-hi-en",
        "department": "Police",
        "urgency": "Critical",
        "loc_idx": 4,
        "summary": "Rising night snatching and knife threats near Tambaram station (Hinglish petition).",
        "reason": "Weapon-involved street crime threatening public safety.",
    },
]


def build_dataset() -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    rng = random.Random(SEED)
    train_val_pool: list[dict[str, Any]] = []
    heldout_test_pool: list[dict[str, Any]] = []
    idx = 1

    # 1. Generate varied English petitions for train/val (~480 petitions: 80 per department)
    train_val_weights = [("Critical", 18), ("High", 24), ("Medium", 22), ("Low", 16)]
    prefixes = [
        "",
        "Respected Sir/Madam, ",
        "Urgent Civic Complaint: ",
        "To the Municipal Commissioner, ",
        "Public Grievance Notice: ",
        "On behalf of our residents welfare association, ",
        "Citizen Portal Submission: ",
        "Ward Residents Appeal: ",
    ]
    suffixes = [
        "",
        " Kindly take immediate action.",
        " Please inspect and resolve at the earliest.",
        " Citizens are facing severe inconvenience.",
        " We have attached local ward details for reference.",
        " Requesting an update with field inspection details.",
        " Local families have reported this repeatedly.",
    ]

    for dept in DEPARTMENTS:
        for urg, count in train_val_weights:
            templates = TEMPLATES[dept][urg]
            for i in range(count):
                tpl = templates[i % len(templates)]
                loc_obj = LOCATIONS[(idx + i) % len(LOCATIONS)]
                days = rng.randint(2, 14)
                hours = rng.randint(6, 48)
                text = tpl["text"].format(loc=loc_obj["location"], days=days, hours=hours)
                text = f"{rng.choice(prefixes)}{text}{rng.choice(suffixes)}".strip()
                summary = tpl["summary"].format(loc=loc_obj["location"], days=days, hours=hours)

                train_val_pool.append(
                    {
                        "id": f"SYN-{idx:04d}",
                        "cluster_id": f"SINGLE-{idx:04d}",
                        "text": text,
                        "language": "en",
                        "department": dept,
                        "urgency": urg,
                        "urgency_reason": tpl["reason"],
                        "summary": summary,
                        "location": loc_obj["location"],
                        "ward": loc_obj["ward"],
                        "city": loc_obj["city"],
                        "lat": round(loc_obj["lat"] + rng.uniform(-0.008, 0.008), 5),
                        "lng": round(loc_obj["lng"] + rng.uniform(-0.008, 0.008), 5),
                        "is_duplicate_cluster": False,
                    }
                )
                idx += 1

    # 2. Generate large held-out test set from UNSEEN_TEST_TEMPLATES (216 petitions: 36 per department)
    test_weights = [("Critical", 9), ("High", 11), ("Medium", 9), ("Low", 7)]
    for dept in DEPARTMENTS:
        for urg, count in test_weights:
            templates = UNSEEN_TEST_TEMPLATES[dept][urg]
            for i in range(count):
                tpl = templates[i % len(templates)]
                loc_obj = LOCATIONS[(idx + i * 3) % len(LOCATIONS)]
                days = rng.randint(2, 12)
                hours = rng.randint(8, 36)
                text = tpl["text"].format(loc=loc_obj["location"], days=days, hours=hours)
                text = f"{rng.choice(prefixes)}{text}{rng.choice(suffixes)}".strip()
                summary = tpl["summary"].format(loc=loc_obj["location"], days=days, hours=hours)

                heldout_test_pool.append(
                    {
                        "id": f"SYN-{idx:04d}",
                        "cluster_id": f"TEST-SINGLE-{idx:04d}",
                        "text": text,
                        "language": "en",
                        "department": dept,
                        "urgency": urg,
                        "urgency_reason": tpl["reason"],
                        "summary": summary,
                        "location": loc_obj["location"],
                        "ward": loc_obj["ward"],
                        "city": loc_obj["city"],
                        "lat": round(loc_obj["lat"] + rng.uniform(-0.008, 0.008), 5),
                        "lng": round(loc_obj["lng"] + rng.uniform(-0.008, 0.008), 5),
                        "is_duplicate_cluster": False,
                    }
                )
                idx += 1

    # 3. Add intentional paraphrased duplicate clusters (16 clusters -> assigned across train/val/test)
    dup_records: list[dict[str, Any]] = []
    for cluster in DUPLICATE_CLUSTERS:
        loc_obj = LOCATIONS[cluster["loc_idx"]]
        for variant in cluster["variants"]:
            dup_records.append(
                {
                    "id": f"SYN-{idx:04d}",
                    "cluster_id": cluster["cluster_id"],
                    "text": variant,
                    "language": "en",
                    "department": cluster["department"],
                    "urgency": cluster["urgency"],
                    "urgency_reason": cluster["reason"],
                    "summary": cluster["summary"],
                    "location": loc_obj["location"],
                    "ward": loc_obj["ward"],
                    "city": loc_obj["city"],
                    "lat": round(loc_obj["lat"] + rng.uniform(-0.003, 0.003), 5),
                    "lng": round(loc_obj["lng"] + rng.uniform(-0.003, 0.003), 5),
                    "is_duplicate_cluster": True,
                }
            )
            idx += 1

    # 4. Build multilingual test set
    ml_records: list[dict[str, Any]] = []
    for m_idx, item in enumerate(MULTILINGUAL_PETITIONS, start=1):
        loc_obj = LOCATIONS[item["loc_idx"]]
        ml_records.append(
            {
                "id": f"ML-{m_idx:04d}",
                "cluster_id": f"ML-{m_idx:04d}",
                "text": item["text"],
                "language": item["language"],
                "department": item["department"],
                "urgency": item["urgency"],
                "urgency_reason": item["reason"],
                "summary": item["summary"],
                "location": loc_obj["location"],
                "ward": loc_obj["ward"],
                "city": loc_obj["city"],
                "lat": loc_obj["lat"],
                "lng": loc_obj["lng"],
                "is_duplicate_cluster": False,
            }
        )

    return train_val_pool, heldout_test_pool, dup_records, ml_records


def group_split(
    train_val_pool: list[dict[str, Any]],
    heldout_test_pool: list[dict[str, Any]],
    dup_records: list[dict[str, Any]],
    seed: int = SEED,
) -> tuple[list, list, list]:
    """Split by cluster_id and unseen templates so duplicate clusters and test templates NEVER leak."""
    rng = random.Random(seed)
    dup_by_cluster: dict[str, list[dict[str, Any]]] = {}
    for rec in dup_records:
        dup_by_cluster.setdefault(rec["cluster_id"], []).append(rec)

    dup_clusters = list(dup_by_cluster.keys())
    rng.shuffle(dup_clusters)

    # Split 16 duplicate clusters cleanly: 8 train, 4 val, 4 test
    n_dup = len(dup_clusters)
    n_dup_train = max(1, int(0.50 * n_dup))
    n_dup_val = max(1, int(0.25 * n_dup))
    train_dup_cids = set(dup_clusters[:n_dup_train])
    val_dup_cids = set(dup_clusters[n_dup_train : n_dup_train + n_dup_val])
    test_dup_cids = set(dup_clusters[n_dup_train + n_dup_val :])

    # Split train_val_pool 80/20 into train and val
    tv_shuffled = list(train_val_pool)
    rng.shuffle(tv_shuffled)
    split_idx = int(0.80 * len(tv_shuffled))

    train = tv_shuffled[:split_idx] + [r for r in dup_records if r["cluster_id"] in train_dup_cids]
    val = tv_shuffled[split_idx:] + [r for r in dup_records if r["cluster_id"] in val_dup_cids]
    test = list(heldout_test_pool) + [r for r in dup_records if r["cluster_id"] in test_dup_cids]

    rng.shuffle(train)
    rng.shuffle(val)
    rng.shuffle(test)
    return train, val, test


def build_duplicate_pairs(records: list[dict[str, Any]], seed: int = SEED) -> list[dict[str, Any]]:
    """Create labeled positive & hard-negative pairs for duplicate detection evaluation."""
    rng = random.Random(seed)
    by_cluster: dict[str, list[dict[str, Any]]] = {}
    for r in records:
        by_cluster.setdefault(r["cluster_id"], []).append(r)

    pairs: list[dict[str, Any]] = []
    for cid, items in by_cluster.items():
        if len(items) >= 2:
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    pairs.append(
                        {
                            "id_a": items[i]["id"],
                            "id_b": items[j]["id"],
                            "text_a": items[i]["text"],
                            "text_b": items[j]["text"],
                            "loc_a": items[i]["location"],
                            "loc_b": items[j]["location"],
                            "dept_a": items[i]["department"],
                            "dept_b": items[j]["department"],
                            "is_duplicate": 1,
                        }
                    )

    # Generate equal number of hard-negative pairs (same department, different cluster/issue)
    n_pos = len(pairs)
    singletons = [r for r in records if not r["is_duplicate_cluster"]]
    neg_count = 0
    attempts = 0
    while neg_count < n_pos * 2 and attempts < 2000:
        attempts += 1
        a, b = rng.sample(singletons, 2)
        if a["cluster_id"] != b["cluster_id"] and a["summary"] != b["summary"]:
            pairs.append(
                {
                    "id_a": a["id"],
                    "id_b": b["id"],
                    "text_a": a["text"],
                    "text_b": b["text"],
                    "loc_a": a["location"],
                    "loc_b": b["location"],
                    "dept_a": a["department"],
                    "dept_b": b["department"],
                    "is_duplicate": 0,
                }
            )
            neg_count += 1
    return pairs


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    train_val_pool, heldout_test_pool, dup_records, ml_records = build_dataset()
    records = train_val_pool + heldout_test_pool + dup_records
    train, val, test = group_split(train_val_pool, heldout_test_pool, dup_records)
    dup_pairs = build_duplicate_pairs(records)

    (out_dir / "petitions_all.json").write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "train.json").write_text(json.dumps(train, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "val.json").write_text(json.dumps(val, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "test.json").write_text(json.dumps(test, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "multilingual_test.json").write_text(json.dumps(ml_records, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "duplicate_pairs_test.json").write_text(json.dumps(dup_pairs, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Generated {len(records)} English petitions -> train={len(train)}, val={len(val)}, test={len(test)}")
    print(f"Generated {len(ml_records)} multilingual/code-mixed petitions")
    print(f"Generated {len(dup_pairs)} labeled duplicate evaluation pairs")


if __name__ == "__main__":
    main()
