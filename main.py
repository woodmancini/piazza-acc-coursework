from application import create_app

# we don't actually pass in an argument, so it defaults to the db_engine=engine
app = create_app()