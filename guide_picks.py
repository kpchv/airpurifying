"""Model choices for individual guides. Keys refer to the US models in catalog.py.

Use the manufacturer's specifications linked from each model page. Coverage is
for a single room at 4.8 air changes per hour. A pollutant-specific CADR is
identified separately. Preserve the order in which the options are discussed.
"""

REVISED = "2026-12-31T12:00:00+00:00"

PICKS = {
    "/hepa-air-purifiers-for-allergies/": ("Compare pollen removal by room size", {
        "coway": "For a bedroom or study, Coway lists a pollen clean air delivery rate (CADR) of 277 cubic feet per minute. Allow for separate particle and deodorizing filters.",
        "blue": "For a larger living space, Blueair lists a pollen CADR of 450 cubic feet per minute. Its filter combines mechanical and electrostatic collection.",
    }),
    "/hepa-air-purifiers-for-asthma/": ("Room filters for airborne particles", {
        "core": "For a small bedroom, Levoit lists this model as ozone free. Check the fan speed you can comfortably run overnight.",
        "vital": "For a larger room with pets, the washable prefilter catches loose hair. Keep the main filter on its own replacement schedule.",
    }),
    "/hepa-air-purifiers-for-baby-rooms/": ("Compare footprint and control locks", {
        "core": "The base measures 8.7 inches on each side. Allow extra space for airflow and plan a cord route out of reach of the crib.",
        "vital": "The display lock helps prevent accidental setting changes. Check the controls in the VeSync app as well as the buttons on the unit.",
    }),
    "/hepa-air-purifiers-for-basements/": ("Room options once the basement is dry", {
        "vital": "For a finished basement office, the washable prefilter makes it easier to remove coarse dust between filter changes.",
        "large": "For an open recreation room, compare the 391 CFM clean air delivery rate with your room volume. Size closed rooms separately.",
    }),
    "/hepa-air-purifiers-for-commercial-use/": ("Portable options for individual offices", {
        "vital": "For an enclosed office, compare the 250 CFM clean air delivery rate with the extra airflow your building team requests.",
        "everest": "For a meeting room, adjustable outlet angles let you direct air away from seats. Check noise at the speed needed during meetings.",
    }),
    "/hepa-air-purifiers-for-kitchens/": ("Particle filters for nearby dining areas", {
        "vital": "The particle sensor can help you spot changes after cooking. Keep the intake away from grease and steam.",
        "blue": "For an open kitchen and living area, compare the combined floor area with this rating. Keep using the range hood to capture cooking gases.",
    }),
    "/hepa-air-purifiers-for-mold/": ("For airborne particles after cleanup", {
        "core": "Consider this compact filter for a small, dry room after the moisture problem has been fixed. A purifier cannot remove mold from walls.",
        "large": "For a larger finished space, compare the coverage with the whole open area. Monitor humidity separately from the PM2.5 display.",
    }),
    "/hepa-air-purifiers-for-schools/": ("Two units for a classroom airflow assessment", {
        "large": "Levoit lists a clean air delivery rate of 391 CFM. Ask the facilities team how much airflow is needed beyond the existing ventilation.",
        "everest": "Adjustable vents can help direct the outlet away from desks. Check speech audibility at the fan speed the classroom needs.",
    }),
    "/hepa-air-purifiers-with-activated-carbon-filters/": ("Compare carbon filters for everyday odors", {
        "core": "The three-stage filter includes activated carbon. Check the price of a complete replacement for a small room.",
        "vital": "Levoit includes an activated carbon filter and a washable prefilter. Ask about carbon quantity and capacity for the specific gas you want to reduce.",
    }),
    "/hepa-air-purifiers-with-auto-off-function/": ("Countdown timer or automatic pause?", {
        "core": "Choose a two- to eight-hour countdown when you want the fan to stop at a set time.",
        "coway": "Eco mode can pause the fan after 30 minutes of clean sensor readings and restart it as conditions change. A separate timer sets a fixed stop.",
    }),
    "/hepa-air-purifiers-with-child-lock-feature/": ("What each lock controls", {
        "vital": "Display Lock prevents accidental changes on the control panel. You can also manage the lock from the VeSync app.",
        "blue": "Child lock keeps the fan running and locks the speed and mode control. The power button remains available.",
    }),
    "/hepa-air-purifiers-with-long-filter-life/": ("Compare replacement schedules", {
        "coway": "Coway estimates 12 months for the particle filter and six months for deodorization. Include both parts in your annual budget.",
        "blue": "Blueair estimates up to nine months. Its filter tracker uses fan speed, running time and pollution levels to estimate when a change is due.",
    }),
    "/hepa-air-purifiers-with-low-energy-consumption/": ("Compare power use at the airflow you need", {
        "large": "Levoit rates the unit at 49 watts. Eight hours per day at that power would use about 11.8 kWh in 30 days.",
        "blue": "Blueair lists 46 watts. The same eight-hour schedule at that power would use about 11 kWh in 30 days. Actual use varies with fan speed.",
    }),
    "/hepa-air-purifiers-with-ozone-free-operation/": ("A model with an explicit ozone claim", {
        "core": "Levoit lists the Core 300-P as ozone free. Match the exact model on the label and request its emissions test report if you need independent confirmation.",
    }),
    "/hepa-air-purifiers-with-remote-control/": ("Control from a phone or voice assistant", {
        "vital": "The VeSync app lets you set schedules. Levoit also lists Alexa and Google Assistant support for hands-free changes.",
        "large": "Use the app to change settings or check the filter from another room. If you need a handheld remote, confirm the box contents before ordering.",
    }),
    "/portable-hepa-air-purifiers/": ("Compare weight and floor space", {
        "core": "At 7.9 pounds, the Core is the lighter option for frequent moves between small rooms.",
        "blue": "At 16.2 pounds, the Blueair covers a larger room. Consider how often you would need to carry it upstairs.",
    }),
    "/whole-house-hepa-air-purifiers/": ("Portable alternatives for one occupied room", {
        "core": "For a closed bedroom, a local fan can keep filtering while the central blower is off.",
        "large": "For an open family room, count the adjoining dining space when checking coverage. Rooms behind closed doors need a separate plan.",
    }),
    "/are-air-purifiers-effective-against-viruses-and-bacteria/": ("Compare supplemental particle filtration", {
        "vital": "For a shared room, use the 250 CFM clean air delivery rate as a starting point for sizing. Keep outdoor air ventilation in the plan.",
        "large": "The larger unit offers 391 CFM of clean air delivery. This measures particle filtration and cannot predict infection risk.",
    }),
    "/are-uv-air-purifiers-worth-it-understanding-their-limitations/": ("Two filter-based alternatives to UV", {
        "core": "For a small room, use the 143 CFM clean air delivery rate as a baseline when comparing the cost of a UV feature.",
        "vital": "For a medium room, compare the 250 CFM rating and filter costs with a UV model running at a similar noise level.",
    }),
    "/can-air-purifiers-really-banish-odors-lets-clear-the-air/": ("Compare the odor-filtering stage", {
        "core": "The activated carbon stage is an option for light household odors. Check how often you would need to replace the whole cartridge.",
        "blue": "Blueair lists several filter options. Check whether the package includes the standard Particle & Carbon filter or a different refill.",
    }),
    "/can-air-purifiers-reduce-odors-a-breath-of-fresh-air-in-your-home/": ("Options after you address the odor source", {
        "coway": "Separate deodorizing and particle filters let you replace the odor stage on its own schedule.",
        "vital": "The activated carbon stage targets some odors. The particle sensor cannot tell you when the carbon is exhausted.",
    }),
    "/how-air-purifiers-help-alleviate-allergies/": ("Match the filter to the airborne allergen", {
        "coway": "For seasonal pollen, compare the published pollen CADR of 277 CFM with the room where you spend the most time.",
        "vital": "For a home with pets, the washable screen collects hair before it reaches the main filter. Keep cleaning bedding and upholstery as well.",
    }),
    "/how-air-purifiers-work-improving-the-air-quality-in-our-homes-and-offices/": ("Two ways to move air through a room", {
        "core": "The compact cabinet draws air from around its base. Leave the intake clear when placing it near furniture.",
        "everest": "Four outlet angles let you change the direction of the filtered air. Check the path from the outlet to your seating area.",
    }),
    "/how-often-should-you-change-your-air-purifier-filter/": ("Calendar intervals or a filter tracker?", {
        "coway": "The six-month deodorizing filter and twelve-month particle filter have different schedules. Record each change separately.",
        "blue": "The filter tracker adjusts its estimate using operating conditions. Inspect the washable fabric prefilter separately.",
    }),
    "/nanoparticles-the-invisible-killer-no-one-talks-about/": ("Compare published fine-particle ratings", {
        "coway": "The smoke CADR is 246 CFM. Use it to compare fine-particle delivery, and ask for separate test data for a particular particle size.",
        "blue": "The smoke CADR is 435 CFM. This gives a larger-room comparison without assuming the same performance for every ultrafine particle.",
    }),
    "/the-5-most-asked-questions-about-air-purifiers/": ("Start with the room you use most", {
        "core": "For a small bedroom, check the sleep setting and whether the two- to eight-hour timer fits your routine.",
        "vital": "For a shared room, a washable prefilter and an app-based schedule can simplify everyday maintenance.",
    }),
    "/the-impact-of-air-purifiers-on-indoor-air-quality-a-comprehensive-review-of-scientific-research-and-consumer-insights/": ("How to compare particle delivery in practice", {
        "coway": "Coway lists 249 CFM for dust and 277 CFM for pollen. Choose the measure that matches your question.",
        "blue": "Blueair lists 452 CFM for dust and 450 CFM for pollen. These are equipment measurements. Individual health outcomes vary.",
    }),
    "/ulpa-vs-hepa-filter-whats-the-difference/": ("Room purifiers to compare before considering ULPA", {
        "coway": "Coway specifies a replaceable HEPA filter and a dust CADR of 249 CFM. Ask for the same whole-unit measurement on a competing design.",
        "blue": "This model combines mechanical and electrostatic filtration. Its 452 CFM dust CADR helps compare room delivery across different designs.",
    }),
    "/what-is-an-ulpa-filter/": ("Room filtration alternatives to an ULPA system", {
        "core": "For a small room, compare the complete purifier’s 143 CFM clean air delivery rate with your airflow target.",
        "coway": "For a larger room, compare the separate smoke, dust and pollen ratings. Check the filter specification independently if a particular class is required.",
    }),
    "/who-needs-an-air-purifier/": ("Choose by daily use", {
        "core": "A compact choice for someone who spends most of the day in a small home office and wants a simple timer.",
        "vital": "A wider intake and washable prefilter are useful in a shared room where pets shed hair.",
    }),
    "/why-is-dust-collecting-on-top-of-an-air-purifier/": ("Compare prefilter maintenance", {
        "vital": "A removable, washable prefilter collects coarse debris. Check the screen when airflow drops.",
        "blue": "The outer fabric prefilter makes surface dust easy to spot. Follow the washing instructions and let it dry before refitting.",
    }),
}

# These devices serve different functions from the consumer purifier catalog.
# Link to the exact manufacturer documentation instead of guessing an ASIN.
EQUIPMENT = {
    "/hepa-air-purifiers-for-hospitals/": ("Equipment for the facility team to evaluate", (
        ("Camfil CamCleaner CC500", "Camfil offers recirculation and exhaust configurations. Ask facility engineers to review the intended room pressure and installation requirements.",
         "https://www.camfil.com/en-us/products/air-cleaners--air-purifiers/city-range/city/camcleaner-cc500"),
        ("Camfil City M", "A mobile unit with HEPA and activated carbon filters. Have infection prevention staff assess the location and filter servicing plan before use.",
         "https://www.camfil.com/en/products/air-cleaners-%2C-a-%2C-air-purifiers/city-air-purifiers/city/city-m"),
    )),
    "/top-5-best-rated-air-quality-measuring-devices-on-amazon/": ("Choose a monitor by what you want to measure", (
        ("Airthings View Plus", "For tracking cooking particles, compare its PM2.5 readings before and after using the range hood. It also measures carbon dioxide and radon.",
         "https://www.airthings.com/products/indoor-air-quality/view-plus"),
        ("Airthings Wave Enhance", "For a bedroom, use the carbon dioxide and humidity readings to follow overnight changes. Choose a monitor with a particle sensor if you also need PM2.5.",
         "https://www.airthings.com/wave-enhance"),
    )),
}
