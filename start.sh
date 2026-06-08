#!/bin/bash
cd /Volume4/volume4_nvme/kentsrepertory/src/kentrepertory
source venv/bin/activate
nohup python backend/main.py > app.log 2>&1 &
