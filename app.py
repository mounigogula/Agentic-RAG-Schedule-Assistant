
import streamlit as st
import json
import re
from datetime import datetime

# =========================================================
# LOAD SCHEDULE
# =========================================================

with open("schedule_data.json", "r") as f:
    schedule = json.load(f)


# =========================================================
# SAVE SCHEDULE
# =========================================================

def save_schedule():
    with open("schedule_data.json", "w") as f:
        json.dump(schedule, f, indent=4)


# =========================================================
# GET SCHEDULE
# =========================================================

def get_schedule(query):

    query = query.lower()

    results = []

    for event in schedule:

        text = (
            event["title"] + " " +
            event["type"] + " " +
            event["date"] + " " +
            event["description"]
        ).lower()

        if any(word in text for word in query.split()):
            results.append(event)

    if not results:
        results = schedule[:5]

    response = "Relevant schedule information:\n\n"

    for i, event in enumerate(results[:5], 1):

        response += f"""
Event {i}:
Title: {event['title']}
Type: {event['type']}
Date: {event['date']}
Start Time: {event['start']}
End Time: {event['end']}
Location: {event['location']}
Description: {event['description']}

"""

    return response


# =========================================================
# UPDATE SCHEDULE
# =========================================================

def update_schedule(action, event=None, event_id=None):

    global schedule

    # ADD
    if action == "add":

        new_id = f"evt{len(schedule) + 1:03d}"

        event["id"] = new_id

        schedule.append(event)

        save_schedule()

        return f"Event added successfully with ID: {new_id}"


    # UPDATE
    if action == "update":

        for existing in schedule:

            if existing["id"] == event_id:

                existing.update(event)

                save_schedule()

                return f"Event {event_id} updated successfully."

        return f"Event {event_id} was not found."


    # REMOVE
    if action == "remove":

        for existing in schedule:

            if existing["id"] == event_id:

                schedule.remove(existing)

                save_schedule()

                return f"Event {event_id} removed successfully."

        return f"Event {event_id} was not found."

    return "Invalid action."


# =========================================================
# AVAILABILITY
# =========================================================

def check_availability(date, start_time="12:00", end_time="17:00"):

    requested_start = datetime.strptime(
        f"{date} {start_time}",
        "%Y-%m-%d %H:%M"
    )

    requested_end = datetime.strptime(
        f"{date} {end_time}",
        "%Y-%m-%d %H:%M"
    )

    conflicts = []

    for event in schedule:

        if event["date"] != date:
            continue

        event_start = datetime.strptime(
            f"{event['date']} {event['start']}",
            "%Y-%m-%d %H:%M"
        )

        event_end = datetime.strptime(
            f"{event['date']} {event['end']}",
            "%Y-%m-%d %H:%M"
        )

        if event_start < requested_end and event_end > requested_start:

            conflicts.append(event)

    if conflicts:

        result = "You are NOT completely free during this time.\n\n"
        result += "Conflicting events:\n"

        for event in conflicts:

            result += (
                f"- {event['title']} "
                f"({event['start']} - {event['end']})\n"
            )

        return result

    return (
        f"You are FREE on {date} "
        f"from {start_time} to {end_time}."
    )


# =========================================================
# AGENT
# =========================================================

def schedule_agent(user_query):

    query = user_query.lower().strip()


    # -----------------------------------------------------
    # AVAILABILITY
    # -----------------------------------------------------

    if any(word in query for word in [
        "free",
        "available",
        "availability"
    ]):

        if "friday" in query:

            date = "2026-08-21"

        else:

            date_match = re.search(
                r"(august|september)\s+(\d{1,2})",
                query
            )

            if date_match:

                month = date_match.group(1)
                day = int(date_match.group(2))

                month_number = {
                    "august": 8,
                    "september": 9
                }[month]

                date = f"2026-{month_number:02d}-{day:02d}"

            else:

                date = "2026-08-21"


        if "afternoon" in query:

            start_time = "12:00"
            end_time = "17:00"

        elif "morning" in query:

            start_time = "09:00"
            end_time = "12:00"

        elif "evening" in query:

            start_time = "17:00"
            end_time = "21:00"

        else:

            start_time = "09:00"
            end_time = "17:00"


        return check_availability(
            date,
            start_time,
            end_time
        )


    # -----------------------------------------------------
    # ADD
    # -----------------------------------------------------

    if any(word in query for word in [
        "add",
        "schedule",
        "create",
        "book"
    ]):

        date_match = re.search(
            r"(august|september)\s+(\d{1,2})",
            query
        )

        if date_match:

            month = date_match.group(1)
            day = int(date_match.group(2))

            month_number = {
                "august": 8,
                "september": 9
            }[month]

            date = f"2026-{month_number:02d}-{day:02d}"

        else:

            date = "2026-09-15"


        time_match = re.search(
            r"(\d{1,2})\s*(am|pm)",
            query
        )

        if time_match:

            hour = int(time_match.group(1))

            if time_match.group(2) == "pm" and hour != 12:
                hour += 12

            if time_match.group(2) == "am" and hour == 12:
                hour = 0

            start = f"{hour:02d}:00"
            end = f"{hour + 1:02d}:00"

        else:

            start = "15:00"
            end = "16:00"


        if "appointment" in query:

            event_type = "appointment"
            title = "New Appointment"

        elif "workshop" in query:

            event_type = "workshop"
            title = "New Workshop"

        elif "task" in query:

            event_type = "task"
            title = "New Task"

        else:

            event_type = "meeting"
            title = "New Meeting"


        new_event = {

            "title": title,
            "type": event_type,
            "date": date,
            "start": start,
            "end": end,
            "location": "Online",
            "description": f"Event created from user request: {user_query}"

        }

        return update_schedule(
            "add",
            new_event
        )


    # -----------------------------------------------------
    # REMOVE
    # -----------------------------------------------------

    if any(word in query for word in [
        "remove",
        "delete",
        "cancel"
    ]):

        id_match = re.search(
            r"evt\d+",
            query
        )

        if id_match:

            return update_schedule(
                "remove",
                event_id=id_match.group()
            )

        return "Please provide the event ID."


    # -----------------------------------------------------
    # UPDATE
    # -----------------------------------------------------

    if any(word in query for word in [
        "move",
        "change",
        "update",
        "reschedule"
    ]):

        id_match = re.search(
            r"evt\d+",
            query
        )

        event_id = (
            id_match.group()
            if id_match
            else "evt021"
        )


        time_match = re.search(
            r"(\d{1,2})\s*(am|pm)",
            query
        )

        if time_match:

            hour = int(time_match.group(1))

            if time_match.group(2) == "pm" and hour != 12:
                hour += 12

            if time_match.group(2) == "am" and hour == 12:
                hour = 0

            start = f"{hour:02d}:00"
            end = f"{hour + 1:02d}:00"

        else:

            start = "16:00"
            end = "17:00"


        return update_schedule(
            "update",
            event={
                "start": start,
                "end": end
            },
            event_id=event_id
        )


    # -----------------------------------------------------
    # GET SCHEDULE
    # -----------------------------------------------------

    return get_schedule(user_query)


# =========================================================
# STREAMLIT UI
# =========================================================

st.set_page_config(
    page_title="Agentic RAG Schedule Assistant",
    page_icon="📅",
    layout="centered"
)

st.title("📅 Agentic RAG Schedule Assistant")

st.write(
    "Ask about your schedule, check availability, "
    "or add/update/remove events."
)

st.divider()

query = st.text_input(
    "Enter your schedule request:",
    placeholder="Example: What meetings do I have?"
)

if st.button("Ask Assistant"):

    if query.strip():

        with st.spinner("Thinking..."):

            response = schedule_agent(query)

        st.success(response)


st.divider()

st.subheader("Example Queries")

st.write("• What meetings do I have?")
st.write("• Am I free Friday afternoon?")
st.write("• Add a meeting on September 15 at 3 PM.")
st.write("• Move my meeting to 4 PM.")
st.write("• Remove event evt021.")
