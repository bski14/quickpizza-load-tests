import logging

from locust import events

from lib.thresholds import Limits, evaluate

log = logging.getLogger("gate")


@events.init_command_line_parser.add_listener
def add_limit_arguments(parser):
    group = parser.add_argument_group("pass/fail limits")
    group.add_argument("--max-failure-ratio", type=float, default=0.01)
    group.add_argument("--max-p95-ms", type=float, default=500)


@events.quitting.add_listener
def apply_limits(environment, **_kwargs):
    options = environment.parsed_options
    limits = Limits(options.max_failure_ration, options.max_p95_ms)
    total = environment.stats.total
    problems = evaluate(
        limits,
        total.num_requests,
        total.num_failures,
        total.get_response_time_percentile(0.95) or 0,
    )

    if problems:
        for problem in problems:
            log.error("LIMIT BROKEN: %s", problem)
        environment.process_exit_code = 1
    else:
        log.info("All limits respected")
        environment.process_exit_code = 0
        
