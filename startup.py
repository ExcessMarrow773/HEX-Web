#!./.venv/bin/python3

from django.core.management import ManagementUtility
from dotenv import load_dotenv, get_key, find_dotenv
from django.utils import timezone

import os
import sys
import subprocess

dotenv_path = find_dotenv()
load_dotenv()

os.environ["DJANGO_SETTINGS_MODULE"] = "HEX_Web.settings"

now = timezone.now()
def log(name, value):
	with open("logs.tmp", "a") as f:
		f.write(f"{name}: {value}\n")

log("\nStartup", now)
args = sys.argv[0:]

IP = get_key(dotenv_path, "HOST_IP")
PORT = int(get_key(dotenv_path, "HOST_PORT"))
PROD = get_key(dotenv_path, "PROD") == "True"
AUTOMIGRATE = get_key(dotenv_path, "AUTOMIGRATE") == "True"

if len(args) > 1:
	if args[1] == "dev":
		PROD = False
	elif args[1] == "prod":
		PROD = True

os.environ["prod_extension"] = str(not PROD)

log("PROD", PROD)
log("DEBUG", str(not PROD))

utility = ManagementUtility(["manage.py", "collectstatic", "--no-input"])
utility.execute()

if IP == None:
	raise NameError("HOST_IP enviroment variable not found")
if PORT == None:
	raise NameError("HOST_PORT enviroment variable not found")
if PROD == None:
	raise NameError("PROD enviroment variable not found")
if AUTOMIGRATE == None:
	raise NameError("AUTOMIGRATE enviroment variable not found")

if AUTOMIGRATE == True:
	print("\nAutomigrate enabled, but you still have to create the migrations yourself.\n")
	utility = ManagementUtility(["manage.py", "migrate"])
	utility.execute()

if PROD == True:
	import multiprocessing
	import gunicorn.app.base

	import HEX_Web.wsgi

	def number_of_workers():
		return (multiprocessing.cpu_count() * 2) + 1

	class StandaloneApplication(gunicorn.app.base.BaseApplication):
		def __init__(self, app, options=None):
			self.options = options or {}
			self.application = app
			super().__init__()

		def load_config(self):
			config = {key: value for key, value in self.options.items()
					if key in self.cfg.settings and value is not None}
			for key, value in config.items():
				self.cfg.set(key.lower(), value)

		def load(self):
			return self.application

	options = {
		'bind': '%s:%s' % (IP, PORT),
		'workers': number_of_workers(),
	}
	StandaloneApplication(HEX_Web.wsgi.application, options).run()
	
else:
	utility = ManagementUtility(["manage.py", "runserver", f"{IP}:{PORT}"])
	utility.execute()