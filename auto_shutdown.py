#!/usr/bin/python3
"""Program to shutdown system in case system is left open

This was created to be a part of a cron job as system
was being left open accidentally, so this script so be able to ensure
that system gets shutdown properly.

This works by prompting the user at a user-specified time
that the system will be shutdown and they would have a time limit
that is also user specified (1 minute by default) to ensure
that they can block the process if they are still using it by then.
"""

import argparse
import textwrap
from datetime import datetime, time, timedelta, timezone

TIME_UNIT_MAPPER = {
    "seconds": "seconds",
    "sec": "seconds",
    "s": "seconds",
    "minutes": "minutes",
    "min": "minutes",
    "m": "minutes",
    "hours": "hours",
    "hrs": "hours",
    "h": "hours",
}


def get_system_local_timezone():
    return datetime.now(timezone.utc).astimezone().tzinfo


class GetTimeObjectOnlyAction(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        setattr(namespace, self.dest, getattr(values, "time", values))


class GetTimeUnitAction(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        setattr(namespace, self.dest, TIME_UNIT_MAPPER.get(values))


class GetDurationTimeDeltaAction(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        try:
            unit = namespace.time_unit
        except AttributeError:
            unit = "seconds"
        timedelta_data = {TIME_UNIT_MAPPER[unit]: values}
        timedelta_obj = timedelta(**timedelta_data)
        setattr(namespace, self.dest, timedelta_obj)


def get_arguments():
    parser = argparse.ArgumentParser(
        description=textwrap.dedent(
            """
        Program to shutdown system in case system is left open

        This was created to be a part of a cron job as system
        was being left open accidentally, so this script so be able to ensure
        that system gets shutdown properly.

        This works by prompting the user at a user-specified time
        that the system will be shutdown and they would have a time limit
        that is also user specified (1 minute by default) to ensure
        that they can block the process if they are still using it by then."""
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )

    trigger_time_help = """\
    Specify the trigger time at which script should be checked.
    Note that this will only be used to validate whether it is
    greater than equal to the specified time and will not
    actually specify when this program will trigger.

    It has been done like this as we are relying on the cronjob
    to trigger this function at the specified time. Otherwise,
    we would need to find another way to keep running this script
    in the background, which is just a bad idea.

    Please note that the time format must be in valid ISO 8601 Format.
    And note that only the time part and any optional tzinfo provided
    will be extracted from the given value.
    """

    system_local_now = datetime.now(tz=get_system_local_timezone())
    parser.add_argument(
        "-tt",
        "--trigger-time",
        # nargs="?",
        type=time.fromisoformat,
        default=time(
            hour=0,
            minute=0,
            second=0,
            tzinfo=system_local_now.tzinfo,
        ),
        action=GetTimeObjectOnlyAction,
        help=textwrap.dedent(trigger_time_help),
    )
    parser.add_argument(
        "-tu",
        "--time-unit",
        type=str,
        choices=TIME_UNIT_MAPPER,
        default="seconds",
        action=GetTimeUnitAction,
        help="Specify the unit of the time duration.",
    )
    parser.add_argument(
        "-td",
        "--time-delta",
        type=int,
        default=1,
        action=GetDurationTimeDeltaAction,
        help="Specify the time limit duration. After the specified duration time units have passed "
        + "and the user has not blocked this program, then the system will be forced to shutdown.",
    )
    args = parser.parse_args()

    # Could not figure out how to do this using actions
    if isinstance(args.time_delta, int):
        timedelta_obj = timedelta(**{args.time_unit: args.time_delta})
        args.time_delta = timedelta_obj

    return args


if __name__ == "__main__":
    args = get_arguments()
    print(args)
