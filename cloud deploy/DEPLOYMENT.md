# Deployment Guide: Attendance Automation Web Service

This guide explains how to deploy your attendance automation tool as a **Web Service** on Render.

## Prerequisites
1. A **GitHub** account.
2. A **Render** account (https://render.com).

## Step 1: Push Code to GitHub
Push this entire project to your GitHub repository.
1. `git add .`
2. `git commit -m "Update to Web Service"`
3. `git push`

## Step 2: Deploy on Render
1. **Login to Render**.
2. Click **New +** and select **Web Service**.
3. Connect your **GitHub Repository**.
4. **Configuration**:
   - **Name**: `attendance-bot-web`
   - **Runtime**: `Docker`
   - **Build Context Directory**: `cloud deploy` (IMPORTANT: Enter this exactly)
   - **Dockerfile Path**: `Dockerfile` (or `cloud deploy/Dockerfile` if it asks relative to repo root).
   - **Instance Type**: Free (or higher).
   
5. Click **Create Web Service**.

## Usage
- Once deployed, Render will give you a URL (e.g., `https://attendance-bot-web.onrender.com`).
- Open this URL in your browser.
- Enter your **PRN** (Default `24UCS056` auto-fills the DOB).
- Select the **Date** and click **Check Attendance**.
- Wait 20-30 seconds for the scraping to complete.
- View your report!

## Troubleshooting
- **Timeout**: The free tier of Render might spin down. The first request might take a minute to wake it up.
- **Scraping Time**: If the attendance check takes longer than 60-120 seconds, the browser connection might time out. The Dockerfile is set to a 120s timeout.
