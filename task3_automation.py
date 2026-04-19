import re
import os
import csv
import shutil
from datetime import datetime
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
from html.parser import HTMLParser

# task automation project for codealpha internship
# this program has 3 tools in one
# tool 1 - finds email addresses from text
# tool 2 - gets the title from any website
# tool 3 - sorts files into folders by type


# ================================
# TOOL 1 - EMAIL EXTRACTOR
# ================================

# this pattern matches anything that looks like an email address
# example: name@something.com
email_pattern = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")

def find_emails():

    print("")
    print("=== Email Extractor ===")
    print("This tool finds all email addresses from any text")
    print("")
    print("1 - Type or paste your own text")
    print("2 - Use a sample text to see how it works")
    print("")
    
    choice = input("Enter 1 or 2: ")

    if choice == "2":
        # i made some sample text with emails inside for demo
        text = """
        Hello everyone, you can reach our team at info@codealpha.tech
        For support email us at support@codealpha.tech
        Our HR department is at hr@company.com
        You can also contact sales@business.org or admin@mysite.co.uk
        Invalid ones like @broken or noatsign will be skipped automatically
        """
        print("")
        print("Sample text:")
        print(text)

    else:
        print("Paste your text below")
        print("When you are done type DONE and press enter")
        print("")
        lines = []
        while True:
            line = input()
            if line.upper() == "DONE":
                break
            lines.append(line)
        text = "\n".join(lines)

    # find all emails in the text using the pattern
    all_emails = email_pattern.findall(text)

    if len(all_emails) == 0:
        print("No email addresses found in the text")
        return

    # remove duplicate emails
    unique_emails = []
    for email in all_emails:
        email = email.lower()
        if email not in unique_emails:
            unique_emails.append(email)

    # sort alphabetically
    unique_emails.sort()

    print("")
    print("Results:")
    print("Total emails found:", len(all_emails))
    print("Unique emails:", len(unique_emails))
    print("")

    for i in range(len(unique_emails)):
        print(str(i + 1) + ". " + unique_emails[i])

    # save results to a csv file
    file = open("emails_result.csv", "w", newline="")
    writer = csv.writer(file)
    writer.writerow(["No", "Email", "Domain"])
    for i in range(len(unique_emails)):
        email = unique_emails[i]
        domain = email.split("@")[1]
        writer.writerow([i + 1, email, domain])
    file.close()

    print("")
    print("Saved to emails_result.csv")
    print("You can open it in Microsoft Excel")


# ================================
# TOOL 2 - WEBSITE TITLE SCRAPER
# ================================

# this class helps me find the title tag inside html code
class GetTitle(HTMLParser):
    
    def __init__(self):
        super().__init__()
        self.inside_title = False
        self.title_text = ""

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.inside_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.inside_title = False

    def handle_data(self, data):
        if self.inside_title:
            self.title_text = self.title_text + data

def scrape_title(url):
    # add https if user forgot to type it
    if not url.startswith("http"):
        url = "https://" + url

    try:
        req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        response = urlopen(req, timeout=8)
        html_code = response.read().decode("utf-8", errors="ignore")

        parser = GetTitle()
        parser.feed(html_code)

        if parser.title_text != "":
            return parser.title_text.strip(), "OK"
        else:
            return "No title found", "OK"

    except HTTPError as e:
        return "Failed", "HTTP error " + str(e.code)
    except URLError:
        return "Failed", "Could not connect to website"
    except:
        return "Failed", "Something went wrong"

def scrape_websites():

    print("")
    print("=== Website Title Scraper ===")
    print("This tool gets the title of any webpage")
    print("")
    print("1 - Enter your own website links")
    print("2 - Use sample websites to see how it works")
    print("")

    choice = input("Enter 1 or 2: ")

    if choice == "2":
        urls = [
            "https://www.python.org",
            "https://www.github.com",
            "https://www.wikipedia.org",
        ]
        print("")
        print("Using these websites:")
        for url in urls:
            print("-", url)

    else:
        urls = []
        print("")
        print("Enter website links one by one")
        print("Type DONE when finished")
        print("")
        count = 1
        while True:
            url = input("Website " + str(count) + ": ")
            if url.upper() == "DONE":
                break
            if url != "":
                urls.append(url)
                count = count + 1

        if len(urls) == 0:
            print("You did not enter any websites")
            return

    print("")
    print("Getting titles...")
    print("")

    results = []
    for url in urls:
        print("Checking:", url)
        title, status = scrape_title(url)
        print("Title:", title)
        print("Status:", status)
        print("")
        results.append([url, title, status])

    # save to csv
    file = open("titles_result.csv", "w", newline="")
    writer = csv.writer(file)
    writer.writerow(["Website", "Title", "Status", "Date"])
    for row in results:
        writer.writerow(row + [datetime.now().strftime("%Y-%m-%d")])
    file.close()

    print("Saved to titles_result.csv")


# ================================
# TOOL 3 - FILE ORGANIZER
# ================================

# i mapped each file type to a folder name
# so the program knows where to move each file
categories = {
    "Images"    : [".jpg", ".jpeg", ".png", ".gif", ".bmp"],
    "Documents" : [".pdf", ".docx", ".doc", ".xlsx", ".txt", ".csv"],
    "Videos"    : [".mp4", ".avi", ".mkv", ".mov"],
    "Music"     : [".mp3", ".wav", ".flac", ".aac"],
    "Code"      : [".py", ".js", ".html", ".css", ".java"],
    "Archives"  : [".zip", ".rar", ".7z", ".tar"],
}

def which_folder(filename):
    # get the file extension like .jpg or .pdf
    dot = filename.rfind(".")
    if dot == -1:
        return "Others"
    ext = filename[dot:].lower()

    # check which category it belongs to
    for folder_name in categories:
        if ext in categories[folder_name]:
            return folder_name

    return "Others"

def organize_files():

    print("")
    print("=== File Organizer ===")
    print("This tool sorts files into folders by their type")
    print("")
    print("1 - Organize a real folder on my computer")
    print("2 - Demo mode - see how it works without moving real files")
    print("")

    choice = input("Enter 1 or 2: ")

    if choice == "2":
        # demo with fake filenames
        demo = [
            "photo.jpg", "selfie.png", "resume.pdf",
            "report.docx", "movie.mp4", "song.mp3",
            "code.py", "webpage.html", "data.csv",
            "backup.zip", "notes.txt", "budget.xlsx"
        ]

        print("")
        print("These are the demo files:")
        for f in demo:
            print(" -", f)

        print("")
        print("After organizing they would go into:")
        print("")

        # sort each file into its folder
        sorted_result = {}
        for f in demo:
            folder = which_folder(f)
            if folder not in sorted_result:
                sorted_result[folder] = []
            sorted_result[folder].append(f)

        for folder in sorted_result:
            print(folder + "/")
            for f in sorted_result[folder]:
                print("    -->", f)
            print("")

        print("Total files:", len(demo))

    else:
        folder_path = input("Type the folder path you want to organize: ")

        if not os.path.isdir(folder_path):
            print("That folder does not exist")
            return

        # get list of all files in the folder
        file_list = []
        for item in os.listdir(folder_path):
            full_path = os.path.join(folder_path, item)
            if os.path.isfile(full_path):
                file_list.append(item)

        if len(file_list) == 0:
            print("No files found in that folder")
            return

        print("")
        print("Found", len(file_list), "files")
        print("Moving files now...")
        print("")

        moved = 0
        for filename in file_list:
            folder_name = which_folder(filename)
            
            source = os.path.join(folder_path, filename)
            destination_folder = os.path.join(folder_path, folder_name)
            destination = os.path.join(destination_folder, filename)

            # create the folder if it doesnt exist yet
            if not os.path.exists(destination_folder):
                os.makedirs(destination_folder)

            try:
                shutil.move(source, destination)
                print("Moved", filename, "-->", folder_name)
                moved = moved + 1
            except:
                print("Could not move", filename)

        print("")
        print("Done! Moved", moved, "files")


# ================================
# MAIN MENU
# ================================

print("================================")
print("Task Automation Toolkit")
print("CodeAlpha Python Internship")
print("================================")
print("")

while True:

    print("What do you want to do?")
    print("")
    print("1 - Find emails from text")
    print("2 - Get titles from websites")
    print("3 - Organize files in a folder")
    print("4 - Exit")
    print("")

    user_choice = input("Enter 1, 2, 3 or 4: ")
    print("")

    if user_choice == "1":
        find_emails()

    elif user_choice == "2":
        scrape_websites()

    elif user_choice == "3":
        organize_files()

    elif user_choice == "4":
        print("Goodbye!")
        break

    else:
        print("Please enter 1, 2, 3 or 4")

    print("")
    print("--------------------------------")
    print("")
