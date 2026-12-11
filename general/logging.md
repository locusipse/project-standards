# Logging

The shape of a log record, so that every component that logs writes records
a reader, a query and a telemetry collector can treat the same way. These
rules hold in every language; a language guide says which library writes
the records. A tool that prints its results instead of logging
([`python:no-logging`](../python/docs/style.md#pythonno-logging--tools-print-json-and-write-evidence-files-logging-waits-for-a-service))
is not affected.

## The record

### log:record-shape — A log record carries a level, a component, a fixed message and typed fields

Every log record a component writes has these parts and no others:

- **time**: when it was written, in UTC.
- **level**: one of `trace`, `debug`, `info`, `warn`, `error` or
  `critical`. `error` is a failure the component could not recover from in
  the operation at hand; `warn` is one it recovered from or refused on
  purpose; `critical` is one after which the program stops or can no longer
  do its work. A library with other level names maps each to the nearest of
  these six when it writes the record.
- **component**: a dotted, lower-case name for the part of the program
  that writes it, such as `store.migrate` or `http.server`. A component's
  name is stable: a query filters on it.
- **message**: a short, fixed text that names what happened, such as
  `migration applied`. It carries no values; the same event always has the
  same message.
- **fields**: key and value pairs that hold the values. Keys are
  `snake_case`; values are strings, integers or booleans, never nested.
  An identifier of the work the record belongs to is a field named for it
  with `_id`, such as `request_id` or `job_id`, whenever there is one.
- **trace and span**: when the record is written inside a trace span on the
  same thread, `trace_id` and `span_id` of that span, so a slow span leads to
  its records.

Values identify and measure: identifiers, names, counts, sizes, durations,
digests, outcomes and error codes. A field never holds a secret, a
credential, or text a user or a model wrote.

When the records are exported through OpenTelemetry, the level is the
record's severity: `trace`, `debug`, `info`, `warn`, `error` and `critical`
are the severity numbers 1, 5, 9, 13, 17 and 21 (`TRACE`, `DEBUG`, `INFO`,
`WARN`, `ERROR` and `FATAL`), and the level's name is the severity text. The
message is the record's body, the component and the fields are its
attributes, and the trace and span ids are its own.

Why: a fixed message and typed fields let a query count and filter records
without parsing text, the same field names join records from different
components, and the trace and span ids lead from a slow or failed span to
what was logged inside it.

Good:

```json
{
  "time": "2026-01-15T09:30:12.418Z",
  "level": "info",
  "component": "store.migrate",
  "message": "migration applied",
  "fields": {"from_version": 7, "to_version": 8, "job_id": "j-1f3a"},
  "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
  "span_id": "00f067aa0ba902b7"
}
```

Bad:

```json
{
  "time": "2026-01-15 10:30:12",
  "level": "NOTICE",
  "message": "Applied migration 7 -> 8 for job j-1f3a (took 41ms)",
  "context": {"job": {"id": "j-1f3a"}, "prompt": "Summarize the report..."}
}
```

*Status:* proposed
*Check:* review (`log:record-shape`).
*Detect:* search: a log call whose message is built from values, such as
`` `(log|logger)[.:]+\w+\(\s*(f"|`[^`]*\$\{|"[^"]*\{[^"]*\}|.*format\(|.*%)` ``
in `**/*.{c,cc,cpp,cppm,h,hpp,py,ts,tsx,js,zig,swift}`, then judgement: each
match, and every log call in a file that has one, against the parts above.
