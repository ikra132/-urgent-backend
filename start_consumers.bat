
@echo off
title Sellekni - RabbitMQ Consumers

cd /d "D:\dell\Documents\-urgent-backend"

start "ADMIN Consumer" cmd /k "cd /d D:\dell\Documents\-urgent-backend && call venv\Scripts\activate.bat && python services\administration\manage.py consume_profile_events"

start "DIRECTORY Consumer" cmd /k "cd /d D:\dell\Documents\-urgent-backend && call venv\Scripts\activate.bat && python services\directory\manage.py consume_profile_events"

start "PROFILE Consumer" cmd /k "cd /d D:\dell\Documents\-urgent-backend && call venv\Scripts\activate.bat && python services\professional_profile\manage.py consume_admin_events"

echo Les trois consommateurs ont ete lances.
