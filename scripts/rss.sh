#!/bin/bash
# usage: rss.sh PATTERN OUTFILE ; samples total RSS (MB) of processes matching pattern every 10 s
while true; do
  r=$(ps -eo rss,args | grep -F "$1" | grep -v grep | grep -v rss.sh | awk '{s+=$1} END{print int(s/1024)}')
  echo "$(date -u +%T) ${r:-0}" >> "$2"; sleep 10
done
