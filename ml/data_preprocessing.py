"""
Step 1, 2 & 3: CICIDS2017 Collection, Streaming Chunked Preprocessing & Stratified Splitting
- Downloads each of the 8 official CICIDS2017 CSV files one-by-one into an isolated temp cache
  and deletes each downloaded CSV immediately after chunked parsing to stay well within 4 GiB RAM.
- Cleans column names, normalizes attack label encoding (fixing Latin-1 dash artifacts),
  replaces +/-inf with NaN, drops invalid/NaN rows, and deduplicates per chunk in float32.
- Records full corpus distribution (~2.83M raw -> ~2.52M cleaned rows across 15 classes).
- Applies documented stratified class-capping on massive majority classes only
  (retaining 100% of all minority and medium attack classes).
- Performs 60/20/20 stratified Train / Validation / Test split.
- Fits VarianceThreshold feature selection and LabelEncoder strictly on X_train / y_train
  to guarantee zero data leakage.
"""

import gc
import os
import shutil
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
from huggingface_hub import hf_hub_download
from sklearn.feature_selection import VarianceThreshold
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

CICIDS_FILES = [
    "Monday-WorkingHours.pcap_ISCX.csv",
    "Tuesday-WorkingHours.pcap_ISCX.csv",
    "Wednesday-workingHours.pcap_ISCX.csv",
    "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv",
    "Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv",
    "Friday-WorkingHours-Morning.pcap_ISCX.csv",
    "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv",
    "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv",
]

EXPECTED_CLASSES = [
    "BENIGN",
    "FTP-Patator",
    "SSH-Patator",
    "DoS slowloris",
    "DoS Slowhttptest",
    "DoS Hulk",
    "DoS GoldenEye",
    "Heartbleed",
    "Web Attack - Brute Force",
    "Web Attack - XSS",
    "Web Attack - Sql Injection",
    "Infiltration",
    "Bot",
    "PortScan",
    "DDoS",
]

# Cap only ultra-large classes so 100% of rare/minority classes are preserved
CLASS_SAMPLE_CAPS: Dict[str, int] = {
    "BENIGN": 48000,
    "DoS Hulk": 20000,
    "PortScan": 20000,
    "DDoS": 20000,
}


def normalize_label(raw_label: str) -> str:
    s = str(raw_label).strip()
    s = s.replace("\ufffd", "-").replace("ï¿½", "-").replace("–", "-").replace("—", "-")
    while "  " in s:
        s = s.replace("  ", " ")
    return s


def load_and_clean_all_files() -> Tuple[pd.DataFrame, Dict[str, Any]]:
    raw_class_counts: Dict[str, int] = {}
    cleaned_class_counts: Dict[str, int] = {}
    per_file_stats: List[Dict[str, Any]] = []
    sampled_chunks: List[pd.DataFrame] = []

    raw_total = 0
    cleaned_total = 0
    feature_columns: List[str] = []

    collected_capped: Dict[str, int] = {k: 0 for k in CLASS_SAMPLE_CAPS}
    per_file_benign_cap = CLASS_SAMPLE_CAPS["BENIGN"] // len(CICIDS_FILES)

    tmp_cache = Path("/tmp/cicids_dl_cache")
    tmp_cache.mkdir(parents=True, exist_ok=True)

    for idx, filename in enumerate(CICIDS_FILES):
        print(f"[{idx + 1}/{len(CICIDS_FILES)}] Downloading & streaming {filename}...")
        dl_path = hf_hub_download(
            repo_id="San0160/CICIDS-2017",
            filename=filename,
            repo_type="dataset",
            local_dir=str(tmp_cache),
        )

        file_raw_rows = 0
        file_clean_rows = 0
        file_vc: Dict[str, int] = {}
        file_benign_taken = 0
        file_parts: List[pd.DataFrame] = []

        # Stream CSV in 120k-row chunks to keep peak memory tiny
        for chunk in pd.read_csv(dl_path, encoding="latin1", chunksize=120_000, low_memory=False):
            chunk.columns = chunk.columns.str.strip()
            if not feature_columns:
                feature_columns = [c for c in chunk.columns if c != "Label"]

            chunk["Label"] = chunk["Label"].apply(normalize_label)
            file_raw_rows += int(len(chunk))
            raw_total += int(len(chunk))

            for lbl, cnt in chunk["Label"].value_counts().items():
                lbl_s = str(lbl)
                raw_class_counts[lbl_s] = raw_class_counts.get(lbl_s, 0) + int(cnt)

            for col in feature_columns:
                chunk[col] = pd.to_numeric(chunk[col], errors="coerce").astype(np.float32)

            chunk = chunk.replace([np.inf, -np.inf], np.nan)
            chunk = chunk.dropna()
            chunk = chunk.drop_duplicates()

            c_len = int(len(chunk))
            file_clean_rows += c_len
            cleaned_total += c_len

            for lbl, cnt in chunk["Label"].value_counts().items():
                lbl_s = str(lbl)
                file_vc[lbl_s] = file_vc.get(lbl_s, 0) + int(cnt)
                cleaned_class_counts[lbl_s] = cleaned_class_counts.get(lbl_s, 0) + int(cnt)

            for lbl, group in chunk.groupby("Label", sort=False):
                lbl_str = str(lbl)
                if lbl_str == "BENIGN":
                    rem_b = max(0, per_file_benign_cap - file_benign_taken)
                    if rem_b == 0:
                        continue
                    n_take = min(len(group), rem_b)
                    part = group.sample(n=n_take, random_state=42 + idx) if len(group) > n_take else group
                    file_benign_taken += len(part)
                elif lbl_str in CLASS_SAMPLE_CAPS:
                    rem_c = max(0, CLASS_SAMPLE_CAPS[lbl_str] - collected_capped[lbl_str])
                    if rem_c == 0:
                        continue
                    n_take = min(len(group), rem_c)
                    part = group.sample(n=n_take, random_state=42 + idx) if len(group) > n_take else group
                    collected_capped[lbl_str] += len(part)
                else:
                    part = group
                file_parts.append(part)

            del chunk
            gc.collect()

        if file_parts:
            sampled_chunks.append(pd.concat(file_parts, ignore_index=True))
        del file_parts

        # Delete cached CSV immediately to free tmpfs memory
        try:
            if os.path.exists(dl_path):
                os.remove(dl_path)
            hf_hub_cache = tmp_cache / ".cache"
            if hf_hub_cache.exists():
                shutil.rmtree(hf_hub_cache, ignore_errors=True)
        except OSError:
            pass

        per_file_stats.append(
            {
                "filename": filename,
                "raw_rows": file_raw_rows,
                "cleaned_rows": file_clean_rows,
                "classes": file_vc,
            }
        )
        print(f"  Raw: {file_raw_rows:,} -> Cleaned: {file_clean_rows:,} | Classes: {file_vc}")
        gc.collect()

    shutil.rmtree(tmp_cache, ignore_errors=True)

    df_working = pd.concat(sampled_chunks, ignore_index=True)
    del sampled_chunks
    gc.collect()

    before_dedup = int(len(df_working))
    df_working = df_working.drop_duplicates().reset_index(drop=True)
    after_dedup = int(len(df_working))

    working_class_counts = {
        str(k): int(v) for k, v in df_working["Label"].value_counts().to_dict().items()
    }

    missing_expected = [c for c in EXPECTED_CLASSES if c not in working_class_counts]
    if missing_expected:
        raise RuntimeError(f"Missing expected CICIDS2017 classes: {missing_expected}")

    dataset_summary = {
        "source": "San0160/CICIDS-2017 (Official CICIDS2017 ISCX Flow Captures)",
        "official_url": "https://www.unb.ca/cic/datasets/ids-2017.html",
        "files": per_file_stats,
        "raw_total_rows": raw_total,
        "cleaned_total_rows": cleaned_total,
        "working_rows_before_cross_dedup": before_dedup,
        "working_total_rows": after_dedup,
        "sampling_policy": (
            "Retained 100% of all minority and medium attack classes (Heartbleed, SQL Injection, "
            "Infiltration, XSS, Brute Force, Bot, SSH-Patator, DoS Slowhttptest, DoS slowloris, "
            "FTP-Patator, DoS GoldenEye); stratified cap of 48,000 BENIGN (6,000 per day file) "
            "and 20,000 each for DoS Hulk, PortScan, and DDoS to train within 4 GiB RAM."
        ),
        "raw_class_distribution": raw_class_counts,
        "cleaned_class_distribution": cleaned_class_counts,
        "working_class_distribution": working_class_counts,
        "num_classes": len(working_class_counts),
        "raw_feature_count": len(feature_columns),
    }

    return df_working, dataset_summary


def prepare_splits_and_features(
    df_working: pd.DataFrame,
    raw_feature_names: List[str],
    seed: int = 42,
) -> Dict[str, Any]:
    X_raw = df_working[raw_feature_names].to_numpy(dtype=np.float32)
    y_labels = df_working["Label"].to_numpy()

    X_train_full, X_temp, y_train_str, y_temp_str = train_test_split(
        X_raw,
        y_labels,
        test_size=0.40,
        random_state=seed,
        stratify=y_labels,
    )
    X_val_raw, X_test_raw, y_val_str, y_test_str = train_test_split(
        X_temp,
        y_temp_str,
        test_size=0.50,
        random_state=seed,
        stratify=y_temp_str,
    )

    label_encoder = LabelEncoder()
    y_train = label_encoder.fit_transform(y_train_str)
    y_val = label_encoder.transform(y_val_str)
    y_test = label_encoder.transform(y_test_str)
    class_names = [str(c) for c in label_encoder.classes_]

    # Fit VarianceThreshold strictly on X_train_full ONLY (zero data leakage)
    selector = VarianceThreshold(threshold=0.0)
    X_train = selector.fit_transform(X_train_full)
    X_val = selector.transform(X_val_raw)
    X_test = selector.transform(X_test_raw)

    support_mask = selector.get_support()
    selected_features = [
        name for name, keep in zip(raw_feature_names, support_mask) if keep
    ]
    removed_constant_features = [
        name for name, keep in zip(raw_feature_names, support_mask) if not keep
    ]

    feature_stats: List[Dict[str, Any]] = []
    for idx, feat_name in enumerate(selected_features):
        col = X_train[:, idx]
        feature_stats.append(
            {
                "name": feat_name,
                "min": float(np.min(col)),
                "max": float(np.max(col)),
                "mean": float(np.mean(col)),
                "median": float(np.median(col)),
                "std": float(np.std(col)),
            }
        )

    # Stratified search subset from X_train for fast H1-H4 evaluation
    rng = np.random.default_rng(seed)
    search_indices = []
    for cls_idx in range(len(class_names)):
        cls_pos = np.where(y_train == cls_idx)[0]
        if len(cls_pos) > 2000:
            chosen = rng.choice(cls_pos, size=2000, replace=False)
            search_indices.append(chosen)
        else:
            search_indices.append(cls_pos)
    search_idx = np.concatenate(search_indices)
    rng.shuffle(search_idx)

    X_search = X_train[search_idx]
    y_search = y_train[search_idx]

    return {
        "X_train": X_train,
        "y_train": y_train,
        "X_val": X_val,
        "y_val": y_val,
        "X_test": X_test,
        "y_test": y_test,
        "X_search": X_search,
        "y_search": y_search,
        "label_encoder": label_encoder,
        "selector": selector,
        "class_names": class_names,
        "raw_feature_names": raw_feature_names,
        "selected_features": selected_features,
        "removed_constant_features": removed_constant_features,
        "feature_stats": feature_stats,
    }
