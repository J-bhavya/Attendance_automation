# Deployment Guide: Attendance Automation on Render

This guide explains how to deploy your attendance automation script to **Render** using a **GitHub** repository.

## Prerequisites
1. A **GitHub** account.
2. A **Render** account (https://render.com).

## Step 1: Push Code to GitHub
If you haven't already, push this entire project to a new GitHub repository.
1. Initialize git (if not done): `git init`
2. Add files: `git add .`
3. Commit: `git commit -m "Prepare for cloud deployment"`
4. Push to your new GitHub repo.

## Step 2: Deploy on Render
1. **Login to Render**.
2. Click **New +** and select **Cron Job** (recommended for running daily) or **Background Worker**.
   - *Note: Cron Jobs are best for checking attendance once a day.*
3. Connect your **GitHub Repository**.
4. **Configuration**:
   - **Name**: `attendance-bot`
   - **Runtime**: `Docker`
   - **Docker Build Context Directory**: `cloud deploy` (IMPORTANT: Enter this exactly)
   - **Dockerfile Path**: `Dockerfile` (Leave as is, or enter `Dockerfile` if asked relative to context).
   - **Schedule**: `0 9 * * *` (This runs it at 9:00 AM UTC daily. Adjust as needed).
   
5. **Environment Variables**:
   Add the following variables in the "Environment" section:
   - `PRN`: Your PRN (e.g., `24UCS056`)
   - `SEMESTER`: `odd` or `even`
   - `DOB_DAY`: `10`
   - `DOB_MONTH`: `08`
   - `DOB_YEAR`: `2006`

6. Click **Create Cron Job**.

## Verifying Success
- Render will start building the Docker image. This may take a few minutes as it installs Chrome.
- Once built, it will execute according to the schedule.
- You can click **Trigger Now** to run it manually.
- Check the **Logs** tab to see the output (e.g., "Found 5 courses... Result: Present").

## Troubleshooting
- **"DevToolsActivePort file doesn't exist"**: This usually means Chrome failed to start. The provided Dockerfile includes flags (`--no-sandbox`, `--headless`) to prevent this.
- **Login Failed**: Check your `PRN` and DOB variables.
