# Basic setup
The repo is setup with uv, this means you don't need to install the dependencies, you can use ```uv run ``` to run the code


# Create the DB
Create the structure of the db, as found in the diagrams/er_diagram/ikt-proposed-er-diagram.drawio ER diagram

```
uv run scripts/setup_database.py
```

# Load the DB
Load the database with some mock data to then be able to run some queries and test

```
uv run scripts/load_db.py
```

# Run the queries on the data
Run the queries on the data and see the output in the terminal

```
uv run scripts/queries.py
```

*Expected revenue:* gives you an estimate of the revenue by vehicule type (BEV and PHEV). Basically answers how much final tax do we expect
*Additional tax:* How much did the final assessment change the original bills, basically looks at how much the person already wach person already paid and how much they owe and gives the difference