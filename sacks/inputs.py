"""Read frozen features. Validate labels before splitting development and evaluation."""

import pandas as pd


def load(path):
    data = pd.read_csv(path)
    if data.loc[data.season >= 2022, "sack"].notna().any():
        raise ValueError("Evaluation outcomes must remain masked")
    if not data.loc[data.season <= 2021, "sack"].isin([0, 1]).all():
        raise ValueError("Development outcomes must be binary")
    if data.duplicated(["game", "play"]).any():
        raise ValueError("Duplicate game and play identifiers")
    data["home"] = (
        data.game.str.split("_").str[-1].replace({"OAK": "LV"})
        == data.team.replace({"OAK": "LV"})
    ).astype(int)
    data["driveid"] = data.game + "/" + data.drive.astype(str)
    data["short"] = (data.time <= 120).astype(int)
    data["red"] = (data.yard <= 20).astype(int)
    data["season_team"] = data.season.astype(str) + data.team
    data["season_def"] = data.season.astype(str) + data.opp
    all_dev = data[data.season <= 2021].copy()
    data = data[data.down.isin([1, 2, 3, 4])].copy()
    df = data[data.season <= 2021].copy()
    test = data[data.season >= 2022].copy()
    return all_dev, df, test
