# Rackforge

Rackforge is a small backend project I made to learn how network automation works. You describe a server rack in a YAML file, like what switches are in it and what VLAN each port is on, and it checks that everything makes sense and saves it to a database.

From there it generates the config for each switch, so nobody has to type them out by hand. You can also give it the config a switch is actually running and it tells you what's different from what it should be, like if someone changed a VLAN and never told anyone.

Built with Python, FastAPI, Pydantic, Jinja2 and SQLite. Tested with pytest, packaged with Docker, and GitHub Actions runs the tests on every push.
