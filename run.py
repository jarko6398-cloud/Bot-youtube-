name: Auto YouTube Bot Test

on:
  schedule:
    - cron: '0 */2 * * *'
  workflow_dispatch:
    inputs:
      video_url:
        description: 'URL videa'
        required: true
        default: https://youtu.be/KIvBRmmfLRM?is=oJCClQyawyln3SN_
      bots:
        description: 'Koľko rôznych botov (1-5)'
        required: true
        default: '5'
      repeats:
        description: 'Koľkokrát pozrie video každý bot (1-3)'
        required: true
        default: '2'
      watch_sec:
        description: 'Koľko sekúnd pozerať (5-30)'
        required: true
        default: '10'
      pause_sec:
        description: 'Koľko sekúnd čakať pred návratom (5-30)'
        required: true
        default: '10'

jobs:
  run:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: |
          pip install playwright
          playwright install chromium
      - env:
          VIDEO_URL: ${{ github.event.inputs.video_url }}
          BOTS: ${{ github.event.inputs.bots }}
          REPEATS: ${{ github.event.inputs.repeats }}
          WATCH_SEC: ${{ github.event.inputs.watch_sec }}
          PAUSE_SEC: ${{ github.event.inputs.pause_sec }}
          PROXIES: ${{ secrets.PROXY_LIST }}
        run: python run.py
