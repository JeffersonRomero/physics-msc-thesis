from pathlib import Path
from zipfile import ZipFile

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATE = "Date(yyyy:mm:dd)"
TIME = "Time(hh:mm:ss)"
BANDS = ("UV", "VIS", "NIR")
EVENTS = {
    "2018-08-05": (1, 10, 23),
    "2018-08-13": (2, 0, 13),
    "2020-05-03": (3, 0, 20),
    "2020-07-24": (4, 2, 23),
    "2020-07-25": (4, 0, 23),
    "2020-07-26": (4, 0, 23),
    "2021-08-21": (5, 8, 18),
}


def event_flux(archive, date, first_hour, last_hour):
    """Read the original integrated fluxes, aligned by date and UTC hour."""
    rows = []
    compact_date = date.replace("-", "")
    for hour in range(first_hour, last_hour + 1):
        net = {}
        for case in ("aerosol", "NOaerosol"):
            spectra = []
            for band in BANDS:
                name = f"OUTPUTS/{date}/{case}_{band}_{compact_date}_{hour:02d}.txt"
                with archive.open(name) as raw:
                    flux = np.loadtxt(raw.read().splitlines())
                if flux.shape != (2, 6) or not np.isfinite(flux).all():
                    raise ValueError(f"Expected two levels and six finite columns in {name}")
                spectra.append(flux)
            # Rows follow the input directive zout sur toa, and enet is the last column.
            net[case] = sum(spectrum[:, -1] for spectrum in spectra) / 1000
        are = net["aerosol"] - net["NOaerosol"]
        rows.append({
            "timestamp": pd.Timestamp(f"{date} {hour:02d}:00:00"),
            "ARE_sur": are[0],
            "ARE_toa": are[1],
        })
    return pd.DataFrame(rows)


def event_aod(number):
    aod = pd.read_excel(ROOT / f"AOD_Event_{number}_Interpolated.xlsx")
    aod["timestamp"] = pd.to_datetime(
        aod[DATE].astype(str) + " " + aod[TIME].astype(str)
    )
    return aod[["timestamp", "AOD_440nm"]]


def reproduce(windows=EVENTS):
    """Apply the notebook's final hourly selections and daily aggregations."""
    events = []
    with ZipFile(ROOT / "OUTPUTS.zip") as archive:
        for date, (number, first, last) in windows.items():
            data = event_flux(archive, date, first, last)
            data = data.merge(event_aod(number), on="timestamp", how="left", validate="one_to_one")
            valid_aod = data["AOD_440nm"].where(data["AOD_440nm"] > 0)
            data["AFE_sur"] = data["ARE_sur"] / valid_aod
            data["AFE_toa"] = data["ARE_toa"] / valid_aod
            events.append(data)
    hourly = pd.concat(events, ignore_index=True)
    daily = hourly.groupby(hourly["timestamp"].dt.strftime("%Y-%m-%d")).agg(
        AOD_440nm=("AOD_440nm", "mean"),
        AOD_std=("AOD_440nm", "std"),
        ARE_sur=("ARE_sur", "mean"),
        ARE_sur_std=("ARE_sur", "std"),
        ARE_toa=("ARE_toa", "mean"),
        ARE_toa_std=("ARE_toa", "std"),
        AFE_sur=("AFE_sur", "mean"),
        AFE_sur_std=("AFE_sur", "std"),
        AFE_toa=("AFE_toa", "mean"),
        AFE_toa_std=("AFE_toa", "std"),
    )
    daily.index.name = DATE
    return hourly, daily


def main():
    hourly, daily = reproduce()
    reference = pd.read_excel(ROOT / "ARE_AFE_stats.xlsx", index_col=DATE)
    reference.index = reference.index.strftime("%Y-%m-%d")
    pd.testing.assert_frame_equal(daily, reference, rtol=1e-9, atol=1e-9)

    # The text export omits 23:00 UTC on 24 July 2020.
    text_windows = {**EVENTS, "2020-07-24": (4, 2, 22)}
    _, daily_text = reproduce(text_windows)
    text_reference = pd.read_csv(ROOT / "ARE_AFE_stats.txt", index_col=DATE)
    pd.testing.assert_frame_equal(daily_text, text_reference, rtol=1e-9, atol=1e-9)
    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    hourly.to_csv(results / "hourly-radiative-effects.csv", index=False)
    daily.to_csv(results / "daily-radiative-effects.csv")
    daily_text.to_csv(results / "daily-radiative-effects-text-window.csv")

    case = hourly[hourly["timestamp"].dt.strftime("%Y-%m-%d") == "2018-08-05"]
    fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
    ax.plot(case["timestamp"].dt.hour, case["ARE_sur"], "o-", label="Surface")
    ax.plot(case["timestamp"].dt.hour, case["ARE_toa"], "s--", label="Top of atmosphere")
    ax.axhline(0, color="0.55", linewidth=0.8)
    ax.set(xlabel="Hour (UTC)", ylabel="Shortwave ARE (W m⁻²)", title="Ny-Ålesund, 5 August 2018")
    ax.legend()
    fig.savefig(results / "event-1-radiative-effect.png", dpi=160)
    print(daily[["ARE_sur", "ARE_toa"]].round(3).to_string())
    print(f"Verified {len(daily)} daily summaries against ARE_AFE_stats.xlsx and ARE_AFE_stats.txt")


if __name__ == "__main__":
    main()
