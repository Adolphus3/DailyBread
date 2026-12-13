
# Daily Bread
CSC 235 Final Project

## About My Project

Daily Bread is a Bible study website I made to help people
get closer to Jesus and become more consistent with reading
the Bible.

I wanted to create something simple, especially for people
who are new to Christianity and don't know where to start.

The website allows users to read Bible passages, save
verses, write prayers and reflections, and track their
reading progress.

## Main Features

### 1. Bible Reading
- Search for Bible passages.
- Read Scripture in the New International Version (NIV) using the YouVersion Bible API.
- Bookmark passages to read again later.
- Delete bookmarks when they're no longer needed.

### 2. Prayer Journal
- Write and save prayers or reflections.
- Add a Bible reference to an entry if needed.
- Edit previous journal entries.
- Delete entries with a confirmation message.

### 3. Reading Progress
- Mark Bible passages as completed.
- See which passages have been read.
- See the date each passage was completed.
- Remove completed readings if needed.

## Technologies I Used
- Python and Flask for the backend.
- HTML and CSS for the website.
- Bootstrap for styling and layout.
- JavaScript for the delete confirmation.
- SQLite for storing information.
- Jinja2 for displaying database information.
- YouVersion Bible API for retrieving Scripture.

## Database

I created four tables:

1. Users
2. Bookmarks
3. JournalEntries
4. ReadingProgress

I connected these tables using primary keys and foreign
keys. For this project, I focused on getting the main
features working with one demo user.

## How to Run the Website

1. Open the DailyBread project folder.
2. Create a virtual environment if needed.
3. Activate the virtual environment.
4. Install the required packages:

   pip install -r requirements.txt

5. Create a .env file and add a YouVersion API key:

   YVP_APP_KEY=your_api_key_here

6. Run the application:

   python app.py

7. Open http://127.0.0.1:5000 in your browser.

The API key is required for the Bible reading feature
to work.

## What I Learned

This project helped me understand how Flask, databases,
APIs, and frontend code all work together.

One of the biggest things I learned was how to save and
retrieve information using SQLite and display it on
different pages.

I also learned more about connecting an external API,
why it's important to keep API keys private, and how
to handle errors when something doesn't work.

## Future Improvements

In the future, I would like to add personal accounts,
more Bible reading plans, and reminders to help people
stay consistent and possibly create an app. 

For now, I focused on making sure the three main
features worked properly.

## Video Presentation

[Watch my Daily Bread presentation]([https://owlssouthernct.sharepoint.com/sites/TMSCSC235/_layouts/15/stream.aspx?id=%2Fsites%2FTMSCSC235%2FShared%20Documents%2FCSC%20235%2FRecordings%2FMeeting%20in%20CSC%20235%2D20261213%5F164252%2DMeeting%20Recording%2Emp4&referrer=StreamWebApp%2EWeb&referrerScenario=AddressBarCopied%2Eview%2Eaa618f78%2Df501%2D4713%2Daddb%2De29255e7ba47&share=cQoiT7giJ7ZLR5KXBAm0hko7EgUBroolOKcI6A4rbWRGS%5Fqftg)
