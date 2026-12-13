#include <libical/ical.h>
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv)
{
    if (argc == 2) {
        icaltimezone_set_zone_directory(argv[1]);
    }
    const char input[] = "BEGIN:VCALENDAR\r\n"
                         "VERSION:2.0\r\n"
                         "PRODID:-//Example//Calendar//EN\r\n"
                         "BEGIN:VEVENT\r\n"
                         "UID:review@example.org\r\n"
                         "DTSTAMP:20260201T120000Z\r\n"
                         "DTSTART:20260202T093000Z\r\n"
                         "SUMMARY:Review\\, planning\r\n"
                         "END:VEVENT\r\n"
                         "END:VCALENDAR\r\n";
    icalcomponent *calendar = icalcomponent_new_from_string(input);
    if (!calendar) {
        fputs("Could not parse VCALENDAR\n", stderr);
        return 1;
    }
    icalcomponent *event = icalcomponent_get_first_component(calendar, ICAL_VEVENT_COMPONENT);
    const char *summary = event ? icalcomponent_get_summary(event) : NULL;
    int valid = summary && strcmp(summary, "Review, planning") == 0 &&
                icaltime_as_timet(icalcomponent_get_dtstart(event)) == 1770024600;
    icaltimezone *berlin = icaltimezone_get_builtin_timezone("Europe/Berlin");
    icaltimetype winter = icaltime_from_string("20260202T093000Z");
    icaltimetype summer = icaltime_from_string("20260702T093000Z");
    icalcomponent_free(calendar);
    if (!valid) {
        fputs("Unexpected VEVENT summary or UTC start time\n", stderr);
        return 1;
    }
    if (!berlin || icaltimezone_get_utc_offset_of_utc_time(berlin, &winter, NULL) != 3600 ||
        icaltimezone_get_utc_offset_of_utc_time(berlin, &summer, NULL) != 7200) {
        fputs("Unexpected Europe/Berlin winter or summer offset\n", stderr);
        return 1;
    }
    return 0;
}
