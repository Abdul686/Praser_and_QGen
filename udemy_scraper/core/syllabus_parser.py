def parse_syllabus(data):
    syllabus = []
    current_section = None

    for item in data["results"]:
        if item["_class"] == "chapter":
            current_section = item["title"]
            syllabus.append(f"\nSECTION: {current_section}")

        elif item["_class"] == "lecture":
            syllabus.append(f"  LECTURE: {item['title']}")

    return "\n".join(syllabus)