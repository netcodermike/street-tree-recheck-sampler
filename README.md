# Street Tree Recheck Sampler

Choose repeatable reinspection samples across synthetic blocks while honoring risk-independent quotas and historical visits.

![Excerpt from the synthetic sample run](docs/demo.webp)

## Run the sample

Use Python 3.11 or newer. Run these commands from the project directory.

```sh
python app.py sample.json
python check.py
```

Set the sample date, cooldown in days, seed and desired count by block. An inspection fewer days ago than the cooldown excludes a tree. Each block draws from its eligible IDs without replacement. The same seed and candidate IDs reproduce the same draw independent of row order. A quota larger than the eligible pool records a shortfall. Blocks without quotas appear separately.

The project uses the Python standard library. The sample data is synthetic. Replace `sample.json` with another file that follows the same format.

## Report field `alternates`

Identify the next eligible backup tree per requested block in seeded order, or null when exhausted. JSON input supports UTF-8 with or without a byte order mark.
