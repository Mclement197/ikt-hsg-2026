Three level model ANSI-SPARC 19/42 : data modelling
answer the questions in 23/42 : data modelling
Codd's 12 rules for a true relational db 10/64 Database systems and business intelligence
BUsiness requirements for databases 11-12/64 Database systems and business intelligence
maybe try and use the model the course is based on slide 9/48 IT strtegy and entreprise transformation

Slide 1: intro of the problem I am solving
- The UK government relies strongly on fuel taxes to finance road infrastructures
- With the rise of electric/hybrid cars, people don't pay the fule tax anymore because they don't use fuel (or not as much)
- this is why the UK government now adds a tax per km on BEV and PHEV of 3p/mile and 1.5p/mile respectively
- the goal of this project is to design how this can be done and implement on the technical side ^

Slide 2-5, 3 assumptions per slide, should be very short, around 1 or 2 min for all:
- starting with the assumptions, they remain straightforward while as realistic as possible
1. annual tax period -> tax is computed and paid once per year 1 April to 31 May 
    This is done this way for two reasons, because the eVED is scehduled to be introduced on 1 April 2028 and because this is the financial reporting and budgeting cycle of the uk government
2. Fixed rates of BEV: 3p/mile and PHEV: 1.5P/mile
    This is in the case we assume this doesnt change 
3. Advance payments: Owners initally pay based on estimated mileage
    makes revenue more predictable for gov and reduced default risk
4. Verified Mileage: ACtual mileage is determined by authorised inspection centers
    This is so that we are sure there is no cheating with the mileage of cars
5. No GPS tracking: everything is done by the odometer in the car
    This makes it so we don't have to track immense amount of data and also for privacy
6. Owner changes are allowed during the year but they have to be announced
    Else the analysis is just not realistc, an authorised center record the mileage when there is an owner change
7. Individual tax liability
    Each owner pays for the mileage accumulated during their ownership, even if they didn't drive the car
8. No overlapping ownership
    only one owner per car
9. Odomater readings remain comparable over time
    Assumes no cheating with the odometer

Slide 6:
Business process 1:
- value chain (explain why this thing is important)
- explain why we would need this here and why its important

Slide 7:
Business process 1:
- Actual Diagram
- Explain the different parts of it and why its built this way
- Say that its built based on the RASCI

Slide 8:
Business process 1:
- RASCI matrix, show it but don't present it in too much detail

Slide 9:
Business process 2:
- value chain (explain why this thing is important)
- explain why we would need this here and why its important

Slide 10:
Business process 2:
- Actual Diagram
- Explain the different parts of it and why its built this way
- Say that its built based on the RASCI

Slide 11:
Business process 2:
- RASCI matrix, show it but don't present it in too much detail

Slide 12:
Business process 3:
- The BP that gives the authority’s leadership aggregated information for management decisions
- value chain (explain why this thing is important)
- explain why we would need this here and why its important

Slide 13:
Business process 3:
- Actual Diagram
- Explain the different parts of it and why its built this way
- Say that its built based on the RASCI

Slide 14:
Business process 3:
- RASCI matrix, show it but don't present it in too much detail


What should be explained:
- Process boundaries: Why you selected these three processes.
- Responsibilities: Why particular actors perform particular activities.
- Decision logic: Why you use XOR, AND and correction loops.
- Information flow: Why certain data is necessary.
- IT integration: How the systems support the activities.

Slide 15:
Business process 1-3:
Give the link to the html files so they can see the process the employee would undergo in and where in the business process he would be at every step of the process

Slide 16:
ER model
- a basic overveiew of it
- What are the different tables and what they store

Slide 17:
ER model ANSI-SPARC 
- show the three ways to look at the same database (in the case we use odometer reading as example)
- the er diagram with this is in 
example script by chatgpt:
The owner sees the recorded mileage for their vehicle. Our ER diagram shows why we keep a history: we need an opening and a closing reading to calculate the miles driven during the taxable period. Internally, an index on vehicle and date could help SQLite find those readings. Those are the external, conceptual, and internal levels of ANSI-SPARC.

Slide 18:
Answer the questions
1. What information needs do users want the database to cover? 
    Owners need to know what they owe or will be refunded. The tax authority needs the liable owner, vehicle, tax period, estimated mileage, verified mileage, applicable rate, and amount already paid. Management needs expected revenue for planning.
2. Owners need to know what they owe or will be refunded. The tax authority needs the liable owner, vehicle, tax period, estimated mileage, verified mileage, applicable rate, and amount already paid. Management needs expected revenue for planning.
    Owners submit estimates, inspection stations record odometer readings, and the authority reconciles the figures. Two example queries are “Which owners owe additional tax or are due a refund, and how much?” and “How much revenue do we expect by period and vehicle type?”
3. Which reports are needed?
    An individual settlement statement shows the mileage used, final tax, prepayment, and outstanding balance or refund. A management revenue report aggregates expected revenue by period and vehicle type to support budgeting.

Slide 19: