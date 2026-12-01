# What I checked, and what the agent got wrong

## What the agent got wrong

The agent correctly identified all the bugs listed in the README and TASK.md, but I want to flag
two things I had to verify myself rather than take on faith:

1. **The km-to-miles direction.** The comment in `fleet_utils.py` just said `1.609` with a
   question mark. The agent knew the value was wrong but I confirmed the direction: 1 km is
   *less than* 1 mile, so the multiplier must be less than 1 (0.6214), not 1.609 (which would
   be km-per-mile going the other way). I checked with a known fact — London to Paris is roughly
   340 km / 211 miles — before accepting the fix.

2. **The missing-reading fallback in `needs_service()`.** The original code defaulted
   `last_service_km` to `0`, which makes a car with no history look like it has just had a
   service at 0 km and then calculates full odometer wear against that — easily flagging it
   wrongly. The agent's fix (return `False` when the key is absent) is the right call: we have
   no data, so we should not flag. I confirmed this matches the test expectation and the
   `verify.py` check.

## What I checked before I accepted the work

- Ran `python verify.py` and confirmed all checks passed before considering the work done.
- Read the fixed `wear_percent()` function myself: `(km / interval) * 100` with float division
  gives 99.33% for 14,900 / 15,000. The old `//` gave 0 because integer division of 14900 by
  15000 is 0. That is a one-character fix with a large effect.
- Confirmed `SERVICE_INTERVAL_KM = 15000` and `WARN_AT_PERCENT = 80` were not touched in
  either `km_wachter.py` or `settings.cfg`.
- Ran the full pytest suite and confirmed both previously-failing tests now pass, plus the new
  missing-reading test.

## What the data actually said

The obvious prediction — that high-mileage, older cars break down more — does not hold in this
dataset. When you split the 120 cars by `broke_down` and compare column means, `odometer_km`
and `age_years` are almost identical between the two groups.

What *does* separate them is:

- **`km_since_service`**: cars that broke down had, on average, significantly more km since
  their last service than cars that stayed fine. Being deep into the service window is a real
  risk signal.
- **`load_factor`**: cars driven harder (higher load) broke down more often. This makes
  mechanical sense and the data supports it.

The risk score built from these two columns (min-max normalised, averaged to 0–100) concentrates
most of the known breakdowns into the top tier — which is exactly what a useful early-warning
system should do, and which the flat 80%-rule never could.
