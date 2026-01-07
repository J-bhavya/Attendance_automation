from flask import Flask, render_template, request, jsonify
from cloud_attendance import AttendanceAutomation
from datetime import datetime

app = Flask(__name__)

# Default credentials pattern
DEFAULT_PRN = "24UCS056"
DEFAULT_DOB = {"day": "10", "month": "08", "year": "2006"}

@app.route('/')
def home():
    # Render the input form
    return render_template('index.html', 
                         default_prn=DEFAULT_PRN, 
                         default_dob=DEFAULT_DOB,
                         today=datetime.now().strftime('%Y-%m-%d'))

@app.route('/check', methods=['POST'])
def check_attendance():
    try:
        # Get data from form
        prn = request.form.get('prn')
        semester = request.form.get('semester')
        dob_day = request.form.get('dob_day')
        dob_month = request.form.get('dob_month')
        dob_year = request.form.get('dob_year')
        
        # Date processing
        raw_date = request.form.get('date') # comes as YYYY-MM-DD from HTML date input
        if raw_date:
            date_obj = datetime.strptime(raw_date, '%Y-%m-%d')
            target_date = date_obj.strftime('%d-%m-%Y')
            display_date = date_obj.strftime('%d-%m-%Y')
        else:
            target_date = datetime.now().strftime('%d-%m-%Y')
            display_date = target_date

        # Instantiate bot
        bot = AttendanceAutomation(
            prn=prn, 
            dob_day=dob_day, 
            dob_month=dob_month, 
            dob_year=dob_year, 
            semester=semester,
            target_date=target_date
        )
        
        # Run check
        results = bot.run_check()
        
        # Calculate stats for the report
        absent_count = sum(1 for r in results if "Absent" in r["status"])
        present_count = sum(1 for r in results if "Present" in r["status"])
        
        present_records = [r for r in results if "Present" in r["status"] and "Absent" not in r["status"]]
        absent_records = [r for r in results if "Present" not in r["status"] or "Absent" in r["status"]]

        return render_template('report.html', 
                             results=results,
                             absent_count=absent_count,
                             present_count=present_count,
                             present_records=present_records,
                             absent_records=absent_records,
                             display_date=display_date,
                             semester=semester,
                             prn=prn)

    except Exception as e:
        return f"<h1>An error occurred</h1><p>{str(e)}</p>"

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
