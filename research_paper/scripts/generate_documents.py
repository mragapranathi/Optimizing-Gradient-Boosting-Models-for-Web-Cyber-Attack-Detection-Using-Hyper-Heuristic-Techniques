import os
import re
from pathlib import Path
from PIL import Image as PILImage

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# --- Word (python-docx) imports ---
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

# --- PDF (reportlab) imports ---
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    NextPageTemplate,
    PageBreak,
    Paragraph,
    Spacer,
    Image as RLImage,
    Table as RLTable,
    TableStyle,
    KeepTogether,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

ROOT = Path("/app/applet")
PAPER_DIR = ROOT / "research_paper"
FIG_DIR = PAPER_DIR / "figures"

DOCX_PATH = PAPER_DIR / "IEEE_Research_Paper_XGBoost_HyperHeuristic_IDS.docx"
PDF_PATH = PAPER_DIR / "IEEE_Research_Paper_XGBoost_HyperHeuristic_IDS.pdf"

TITLE = "Optimizing XGBoost for Multiclass Network Intrusion Detection Using Hyper-Heuristic Techniques"
AUTHORS = "[Author 1 Full Name]¹, [Author 2 Full Name]¹, and [Author 3 Full Name]¹"
AFFILIATION = "¹[Department Name Placeholder], [Institution / University Name Placeholder], [City, Country Placeholder]"
EMAILS = "Email: {[author1@institution.edu], [author2@institution.edu], [author3@institution.edu]}"

ABSTRACT_TEXT = (
    "Modern enterprise networks and web-facing services face multi-stage cyber threats spanning volumetric "
    "denial-of-service floods, credential brute-forcing, cross-site scripting (XSS), SQL injection, botnets, "
    "and low-footprint infiltration. While Extreme Gradient Boosting (XGBoost) delivers strong discriminative "
    "accuracy on tabular flow telemetry, default hyperparameter configurations struggle under severe multiclass "
    "imbalance across heterogeneous attack families. This paper presents an end-to-end 15-class Network Intrusion "
    "Detection System (NIDS) evaluated on the complete eight-file CICIDS2017 benchmark (2,830,743 raw flows; "
    "2,621,364 cleaned flows) under strict memory-bounded streaming ingestion (4.0 GiB RAM) and zero-leakage "
    "feature preparation. After a stratified 60/20/20 split and training-only variance filtering (reducing "
    "78 raw flow features to 68 active attributes), inverse-frequency sample weighting is paired with a selection "
    "hyper-heuristic optimizer comprising four low-level operators (H1–H4) across a 640,000-configuration "
    "nine-dimensional XGBoost search space. Over 12 search iterations on a stratified search subset, the "
    "hyper-heuristic raised validation Macro F1-score from 0.8858 to 0.9054 via learning-rate and L1/L2 "
    "regularization tuning (H1). Evaluated on an untouched held-out test set of 28,418 flows across all 15 "
    "CICIDS2017 categories, the optimized model improved overall accuracy from 99.16% to 99.19% and weighted "
    "F1-score from 0.9918 to 0.9920, achieving ≥0.99 F1 on 10 attack and benign classes and improving Bot "
    "(+0.0059), DoS Slowhttptest (+0.0029), and Web Attack – Brute Force (+0.0254). Honest class-wise auditing "
    "further reveals a slight test Macro F1 reduction (0.9313 to 0.9280) driven by flow-level feature overlap "
    "between Web Attack – Brute Force and Web Attack – XSS, offering concrete empirical guidance for future "
    "validation-driven optimization without test-set leakage."
)

KEYWORDS_TEXT = (
    "Network intrusion detection, CICIDS2017, multiclass classification, XGBoost, "
    "selection hyper-heuristics, class imbalance, cost-sensitive learning."
)

REFERENCES = [
    "[1] I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, \"Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization,\" in Proc. 4th Int. Conf. Inf. Syst. Security Privacy (ICISSP), 2018, pp. 108–116, doi: 10.5220/0006639801080116.",
    "[2] T. Chen and C. Guestrin, \"XGBoost: A Scalable Tree Boosting System,\" in Proc. 22nd ACM SIGKDD Int. Conf. Knowl. Discov. Data Mining (KDD '16), 2016, pp. 785–794, doi: 10.1145/2939672.2939785.",
    "[3] J. H. Friedman, \"Greedy Function Approximation: A Gradient Boosting Machine,\" Ann. Statist., vol. 29, no. 5, pp. 1189–1232, Oct. 2001, doi: 10.1214/aos/1013203451.",
    "[4] E. K. Burke, M. Gendreau, M. Hyde, G. Kendall, G. Ochoa, E. Özcan, and R. Qu, \"Hyper-heuristics: a survey of the state of the art,\" J. Oper. Res. Soc., vol. 64, no. 12, pp. 1695–1724, 2013, doi: 10.1057/jors.2013.71.",
    "[5] J. H. Drake, A. Kheiri, E. Özcan, and E. K. Burke, \"Recent advances in selection hyper-heuristics,\" Eur. J. Oper. Res., vol. 285, no. 2, pp. 405–428, 2020, doi: 10.1016/j.ejor.2019.07.073.",
    "[6] R. Panigrahi and S. Borah, \"A Detailed Analysis of CICIDS2017 Dataset for Designing Intrusion Detection Systems,\" Int. J. Eng. Technol., vol. 7, no. 3.24, pp. 479–482, 2018, doi: 10.14419/ijet.v7i3.24.22797.",
    "[7] G. Engelen, V. Rimmer, and W. Joosen, \"Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study,\" in 2021 IEEE Security and Privacy Workshops (SPW), 2021, pp. 7–12, doi: 10.1109/SPW53761.2021.00009.",
    "[8] A. Rosay, F. Carlier, E. Cheval, and P. Leroux, \"From CIC-IDS2017 to LYCOS-IDS2017: A corrected dataset for better performance,\" in IEEE/WIC/ACM Int. Conf. Web Intell. Intell. Agent Technol. (WI-IAT '21), Dec. 2021, doi: 10.1145/3486622.3493973.",
    "[9] I. F. Kilincer, F. Ertam, and A. Sengur, \"Machine learning methods for cyber security intrusion detection: Datasets and comparative study,\" Comput. Netw., vol. 188, Art. no. 107840, Apr. 2021, doi: 10.1016/j.comnet.2021.107840.",
    "[10] Z. Ahmad, A. Shahid Khan, C. Wai Shiang, J. Abdullah, and F. Ahmad, \"Network intrusion detection system: A systematic study of machine learning and deep learning approaches,\" Trans. Emerging Telecommun. Technol., vol. 32, no. 1, Art. no. e4150, 2021, doi: 10.1002/ett.4150.",
    "[11] S. S. Dhaliwal, A.-A. Nahid, and R. Abbas, \"Effective Intrusion Detection System Using XGBoost,\" Information, vol. 9, no. 7, Art. no. 149, Jun. 2018, doi: 10.3390/info9070149.",
    "[12] X. Zong, R. Li, and Z. Ye, \"An Intrusion Detection Model Based on Improved Whale Optimization Algorithm and XGBoost,\" in 2021 11th IEEE Int. Conf. Intell. Data Acquis. Adv. Comput. Syst. (IDAACS), Sep. 2021, pp. 542–547, doi: 10.1109/idaacs53288.2021.9660858.",
    "[13] W. Chimphlee and S. Chimphlee, \"Hyperparameters optimization XGBoost for network intrusion detection using CSE-CIC-IDS 2018 dataset,\" IAES Int. J. Artif. Intell. (IJ-AI), vol. 13, no. 1, pp. 817–826, 2024, doi: 10.11591/ijai.v13.i1.pp817-826.",
    "[14] H. He and E. A. Garcia, \"Learning from Imbalanced Data,\" IEEE Trans. Knowl. Data Eng., vol. 21, no. 9, pp. 1263–1284, Sep. 2009, doi: 10.1109/TKDE.2008.239.",
    "[15] N. V. Chawla, K. W. Bowyer, L. O. Hall, and W. P. Kegelmeyer, \"SMOTE: Synthetic Minority Over-sampling Technique,\" J. Artif. Intell. Res., vol. 16, pp. 321–357, 2002, doi: 10.1613/jair.953.",
    "[16] J. Bergstra and Y. Bengio, \"Random Search for Hyper-Parameter Optimization,\" J. Mach. Learn. Res., vol. 13, pp. 281–305, 2012.",
    "[17] F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python,\" J. Mach. Learn. Res., vol. 12, pp. 2825–2830, 2011.",
]

TABLE_1 = [
    ["Study / Ref.", "Benchmark", "Classifier", "Optimization / Imbalance", "Scope & Key Distinction"],
    ["Sharafaldin et al. [1]", "CICIDS2017", "RF, ID3, AdaBoost, MLP", "Default tuning; raw flows", "Introduced 15-class CICFlowMeter benchmark; no hyper-heuristic tuning."],
    ["Dhaliwal et al. [11]", "NSL-KDD", "XGBoost", "Static parameters", "Legacy corpus; did not evaluate 15-class CICIDS2017 skew."],
    ["Panigrahi & Borah [6]", "CICIDS2017", "Dataset Analysis", "Skewness & resampling analysis", "Documented Inf/NaN/duplicate pitfalls; did not optimize XGBoost."],
    ["Zong et al. [12]", "NIDS Benchmarks", "Improved WOA + XGBoost", "Swarm metaheuristic search", "Population continuous search; no modular H1–H4 or web IDS."],
    ["Chimphlee [13]", "CSE-CIC-IDS 2018", "HO-XGBoost", "Hyperparameter tuning", "Evaluated on 2018 dataset; no web-attack val-to-test F1 audit."],
    ["Proposed Work", "Full 8-File CICIDS2017", "15-Class Hist-XGBoost", "H1–H4 Hyper-Heuristic + Balanced Weights", "4 GiB streaming, 78->68 train-only filter, honest 15-class test audit, FastAPI IDS."],
]

TABLE_2 = [
    ["Capture Filename", "Raw Rows", "Cleaned Rows", "Verified Traffic Classes in Capture"],
    ["Monday-WorkingHours.pcap_ISCX.csv", "529,918", "511,162", "BENIGN (511,162)"],
    ["Tuesday-WorkingHours.pcap_ISCX.csv", "445,909", "428,086", "BENIGN (418,697), FTP-Patator (5,933), SSH-Patator (3,456)"],
    ["Wednesday-workingHours.pcap_ISCX.csv", "692,703", "619,730", "BENIGN (424,847), DoS Hulk (173,988), GoldenEye (10,282), slowloris (5,374), Slowhttptest (5,228), Heartbleed (11)"],
    ["Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv", "170,366", "165,330", "BENIGN (163,187), Brute Force (1,470), XSS (652), Sql Injection (21)"],
    ["Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv", "288,602", "257,694", "BENIGN (257,658), Infiltration (36)"],
    ["Friday-WorkingHours-Morning.pcap_ISCX.csv", "191,033", "185,314", "BENIGN (183,366), Bot (1,948)"],
    ["Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv", "286,467", "230,348", "BENIGN (123,905), PortScan (106,443)"],
    ["Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv", "225,745", "223,700", "DDoS (128,019), BENIGN (95,681)"],
    ["Total Across All 8 Captures", "2,830,743", "2,621,364", "15 Total Verified Classes (BENIGN + 14 Attack Categories)"],
]

TABLE_3 = [
    ["Traffic Class (ID)", "Raw", "Cleaned", "Working", "Train (60%)", "Val (20%)", "Test (20%)"],
    ["BENIGN (0)", "2,273,097", "2,178,503", "47,914", "28,748", "9,583", "9,583"],
    ["Bot (1)", "1,966", "1,948", "1,948", "1,169", "390", "389"],
    ["DDoS (2)", "128,027", "128,019", "20,000", "12,000", "4,000", "4,000"],
    ["DoS GoldenEye (3)", "10,293", "10,282", "10,282", "6,169", "2,056", "2,057"],
    ["DoS Hulk (4)", "231,073", "173,988", "20,000", "12,000", "4,000", "4,000"],
    ["DoS Slowhttptest (5)", "5,499", "5,228", "5,228", "3,137", "1,045", "1,046"],
    ["DoS slowloris (6)", "5,796", "5,374", "5,374", "3,224", "1,075", "1,075"],
    ["FTP-Patator (7)", "7,938", "5,933", "5,931", "3,558", "1,186", "1,187"],
    ["Heartbleed (8)", "11", "11", "11", "7", "2", "2"],
    ["Infiltration (9)", "36", "36", "36", "22", "7", "7"],
    ["PortScan (10)", "158,930", "106,443", "20,000", "12,000", "4,000", "4,000"],
    ["SSH-Patator (11)", "5,897", "3,456", "3,219", "1,931", "644", "644"],
    ["Web Attack – Brute Force (12)", "1,507", "1,470", "1,470", "882", "294", "294"],
    ["Web Attack – Sql Injection (13)", "21", "21", "21", "13", "4", "4"],
    ["Web Attack – XSS (14)", "652", "652", "652", "391", "131", "130"],
    ["Total Flows", "2,830,743", "2,621,364", "142,086", "85,251", "28,417", "28,418"],
]

TABLE_4 = [
    ["Hyperparameter", "Baseline", "Candidate Discrete Grid", "Optimized (θ*)"],
    ["learning_rate (η)", "0.10", "{0.03, 0.05, 0.1, 0.15, 0.2}", "0.20"],
    ["max_depth (D_max)", "6", "{4, 5, 6, 7, 8}", "7"],
    ["n_estimators (T)", "100", "{60, 80, 100, 140, 180}", "180"],
    ["subsample (r_sub)", "0.80", "{0.7, 0.8, 0.9, 1.0}", "0.80"],
    ["colsample_bytree (r_col)", "0.80", "{0.6, 0.7, 0.8, 0.9, 1.0}", "0.80"],
    ["min_child_weight (m_min)", "1", "{1, 3, 5, 7}", "5"],
    ["gamma (γ)", "0.00", "{0.0, 0.1, 0.25, 0.5}", "0.00"],
    ["reg_alpha (α)", "0.00", "{0.0, 0.05, 0.1, 0.5}", "0.10"],
    ["reg_lambda (λ)", "1.00", "{0.5, 1.0, 2.0, 5.0}", "2.00"],
]

TABLE_5 = [
    ["Iter.", "Op.", "Heuristic Strategy", "Key Perturbed Parameters", "Val Macro F1", "Best So Far", "Time (s)", "Best?"],
    ["1", "H1", "Learning Rate & Reg.", "η=0.03, α=0.0, λ=2.0", "0.805575", "0.885834", "5.63", "No"],
    ["2", "H2", "Tree Complexity & Pruning", "D_max=5, T=80, m_min=3, γ=0.0", "0.851425", "0.885834", "3.93", "No"],
    ["3", "H3", "Stochastic Sampling", "r_sub=0.7, r_col=1.0", "0.865050", "0.885834", "6.62", "No"],
    ["4", "H4", "Global Exploration", "Global resample (D_max=4, T=60)", "0.843992", "0.885834", "3.13", "No"],
    ["5", "H2", "Tree Complexity & Pruning", "D_max=7, T=180, m_min=5, γ=0.0", "0.895212", "0.895212", "8.46", "Yes"],
    ["6", "H2", "Tree Complexity & Pruning", "D_max=7, T=100, m_min=5, γ=0.1", "0.885608", "0.895212", "5.19", "No"],
    ["7", "H2", "Tree Complexity & Pruning", "D_max=6, T=60, m_min=1, γ=0.5", "0.858340", "0.895212", "3.83", "No"],
    ["8", "H1", "Learning Rate & Reg.", "η=0.10, α=0.1, λ=2.0", "0.894035", "0.895212", "9.42", "No"],
    ["9", "H1", "Learning Rate & Reg.", "η=0.15, α=0.0, λ=5.0", "0.881087", "0.895212", "8.16", "No"],
    ["10", "H1", "Learning Rate & Reg.", "η=0.20, α=0.1, λ=2.0", "0.905378", "0.905378", "7.70", "Yes"],
    ["11", "H2", "Tree Complexity & Pruning", "D_max=4, T=60, m_min=3, γ=0.25", "0.883294", "0.905378", "2.56", "No"],
    ["12", "H1", "Learning Rate & Reg.", "η=0.05, α=0.0, λ=5.0", "0.840142", "0.905378", "9.65", "No"],
]

TABLE_6 = [
    ["Evaluation Metric", "Baseline", "Optimized", "Delta (Δ)"],
    ["Accuracy", "0.991590", "0.991942", "+0.000352"],
    ["Macro Precision", "0.919241", "0.915915", "-0.003326"],
    ["Weighted Precision", "0.992287", "0.992021", "-0.000266"],
    ["Macro Recall", "0.948147", "0.942253", "-0.005894"],
    ["Weighted Recall", "0.991590", "0.991942", "+0.000352"],
    ["Macro F1-Score", "0.931341", "0.927987", "-0.003354"],
    ["Weighted F1-Score", "0.991793", "0.991961", "+0.000168"],
    ["Multiclass Log Loss", "0.025094", "0.028308", "+0.003214"],
    ["Training Time (s)", "17.15", "29.58", "+12.44"],
    ["Prediction Time (s)", "0.417", "0.599", "+0.182"],
    ["Throughput (flows/s)", "68,142", "47,408", "-20,735"],
]

TABLE_7 = [
    ["Traffic Class", "Support", "Base P", "Base R", "Base F1", "Opt P", "Opt R", "Opt F1", "Δ F1"],
    ["BENIGN", "9,583", "0.9988", "0.9938", "0.9963", "0.9988", "0.9943", "0.9965", "+0.0002"],
    ["Bot", "389", "0.9194", "0.9974", "0.9568", "0.9305", "0.9974", "0.9628", "+0.0059"],
    ["DDoS", "4,000", "1.0000", "0.9993", "0.9996", "1.0000", "0.9993", "0.9996", "0.0000"],
    ["DoS GoldenEye", "2,057", "0.9981", "0.9990", "0.9985", "0.9981", "0.9990", "0.9985", "0.0000"],
    ["DoS Hulk", "4,000", "0.9993", "0.9995", "0.9994", "0.9995", "0.9998", "0.9996", "+0.0002"],
    ["DoS Slowhttptest", "1,046", "0.9895", "0.9914", "0.9904", "0.9943", "0.9924", "0.9933", "+0.0029"],
    ["DoS slowloris", "1,075", "0.9944", "0.9935", "0.9940", "0.9935", "0.9953", "0.9944", "+0.0005"],
    ["FTP-Patator", "1,187", "0.9983", "1.0000", "0.9992", "0.9983", "1.0000", "0.9992", "0.0000"],
    ["Heartbleed", "2", "1.0000", "1.0000", "1.0000", "1.0000", "1.0000", "1.0000", "0.0000"],
    ["Infiltration", "7", "0.8750", "1.0000", "0.9333", "0.8750", "1.0000", "0.9333", "0.0000"],
    ["PortScan", "4,000", "0.9970", "0.9995", "0.9983", "0.9970", "0.9995", "0.9983", "0.0000"],
    ["SSH-Patator", "644", "0.9984", "1.0000", "0.9992", "0.9969", "1.0000", "0.9984", "-0.0008"],
    ["Web Attack – Brute Force", "294", "0.7878", "0.6565", "0.7161", "0.7415", "0.7415", "0.7415", "+0.0254"],
    ["Web Attack – Sql Injection", "4", "0.8000", "1.0000", "0.8889", "0.8000", "1.0000", "0.8889", "0.0000"],
    ["Web Attack – XSS", "130", "0.4326", "0.5923", "0.5000", "0.4154", "0.4154", "0.4154", "-0.0846"],
    ["Macro Average / Total", "28,418", "0.9192", "0.9481", "0.9313", "0.9159", "0.9423", "0.9280", "-0.0034"],
]

ALGORITHM_LINES = [
    "Algorithm 1: Selection Hyper-Heuristic XGBoost Optimization",
    "Input:  Search subset D_search (20,415), val set D_val (28,417), grid Theta (|Theta|=640,000),",
    "        defaults theta^(0), heuristics H = {H1, H2, H3, H4}, budget M = 12, seed = 42.",
    "Output: Best configuration theta*, validation trajectory T.",
    "1:  Compute inverse-frequency sample weights w_search on D_search via Eq. (2).",
    "2:  Train XGBoost(D_search; theta^(0), w_search) -> s* <- F1_macro(theta^(0)) via Eq. (11).",
    "3:  Initialize incumbent theta* <- theta^(0), T <- empty.",
    "4:  for m = 1 to M do",
    "5:      Select operator k_m via Eq. (10) (H1-H4 for m <= 4; uniform random for m > 4).",
    "6:      theta^(m) <- H_{k_m}(theta*) via Eq. (9) [perturb designated subspace in Theta].",
    "7:      Train XGBoost(D_search; theta^(m), w_search) and compute s^(m) via Eq. (11).",
    "8:      if s^(m) > s* then s* <- s^(m); theta* <- theta^(m)  [greedy elitist update]",
    "9:      Append (m, H_{k_m}, theta^(m), s^(m), s*) to T.",
    "10: end for",
    "11: return theta*, T",
]

EQ_CACHE = Path("/tmp/eq_cache")

# Shared specification for Equations (1)-(13): identical math, definitions, internal working,
# verified numerical examples, and system purpose across LaTeX, Word (.docx), and PDF (.pdf).
EQUATIONS = {
    1: {
        "stix": [
            r"$\sigma_j^2 = \frac{1}{N_{\mathrm{tr}}} \sum_{i=1}^{N_{\mathrm{tr}}} (x_{i,j}^{\mathrm{raw}} - \bar{x}_j)^2,\ \ S = \{j \in \{1,\ldots,78\} : \sigma_j^2 > 0\}$",
            r"$\mathbf{x}_i = [x_{i,j}^{\mathrm{raw}}]_{j \in S} \in \mathbb{R}^{d},\ \ \ y_i = \mathcal{E}(\mathrm{Label}_i) \in \{0, 1, \ldots, K-1\}$",
        ],
        "docx_lines": [
            "σ<sub>j</sub><sup>2</sup> = (1 / N<sub>tr</sub>) ∑<sub>i=1..N<sub>tr</sub></sub> (x<sub>i,j</sub><sup>raw</sup> − x̄<sub>j</sub>)<sup>2</sup>,   S = { j ∈ {1,…,78} : σ<sub>j</sub><sup>2</sup> > 0 }",
            "<b>x</b><sub>i</sub> = [x<sub>i,j</sub><sup>raw</sup>]<sub>j∈S</sub> ∈ ℝ<sup>d</sup>,     y<sub>i</sub> = E(Label<sub>i</sub>) ∈ {0, 1, …, K−1}",
        ],
        "where": (
            "<i>x</i><sub><i>i</i>,<i>j</i></sub><sup>raw</sup> is the <i>j</i>-th <code>float32</code> feature of raw flow <i>i</i> "
            "(<i>d</i><sub>0</sub> = 78 total columns), <i>x̄</i><sub><i>j</i></sub> is its training mean, "
            "σ<sub><i>j</i></sub><sup>2</sup> is the training population variance, <i>S</i> is the retained index set "
            "(<i>d</i> = |<i>S</i>| = 68 active features), <b>x</b><sub><i>i</i></sub> is the filtered feature vector, "
            "<i>K</i> = 15 is the class count, and <i>E</i>(·) is the alphabetical label encoder (BENIGN → 0 through "
            "Web Attack – XSS → 14)."
        ),
        "internal": (
            "In <code>prepare_splits_and_features</code> (<code>data_preprocessing.py</code>), scikit-learn's "
            "<code>VarianceThreshold(0.0)</code> [17] computes σ<sub><i>j</i></sub><sup>2</sup> across the 85,251 training "
            "rows and discards every column with σ<sub><i>j</i></sub><sup>2</sup> = 0; <code>LabelEncoder</code> is "
            "fit solely on training labels. Both fitted objects then transform <i>D</i><sub>val</sub> and "
            "<i>D</i><sub>test</sub> identically."
        ),
        "example": (
            "<i>Bwd PSH Flags</i> equals 0.0 across all 85,251 training rows, giving σ<sub><i>j</i></sub><sup>2</sup> = 0.0 "
            "(dropped with nine other constant columns), whereas <i>Bwd Packet Length Max</i> varies (σ<sub><i>j</i></sub><sup>2</sup> &gt; 0) "
            "and enters <i>S</i>. Label string <code>\"Web Attack - Brute Force\"</code> encodes to <i>y</i><sub><i>i</i></sub> = 12."
        ),
        "purpose": (
            "Eliminating 10 constant attributes (78 -> 68) cuts memory and avoids redundant tree checks, while integer "
            "label encoding aligns the 15 categories with XGBoost's multiclass API without data leakage."
        ),
    },
    2: {
        "stix": [
            r"$w_i = \frac{N_{\mathrm{split}}}{K \cdot N_{y_i}}, \qquad N_c = \sum_{m=1}^{N_{\mathrm{split}}} \mathbb{I}(y_m = c)$",
        ],
        "docx_lines": [
            "w<sub>i</sub> = N<sub>split</sub> / (K · N<sub>y<sub>i</sub></sub>),     N<sub>c</sub> = ∑<sub>m=1..N<sub>split</sub></sub> I(y<sub>m</sub> = c)",
        ],
        "where": (
            "<i>w</i><sub><i>i</i></sub> &gt; 0 is the sample weight for flow <i>i</i>, <i>N</i><sub>split</sub> is the fitted "
            "training row count (<i>N</i><sub>tr</sub> = 85,251 for full training; <i>N</i><sub>search</sub> = 20,415 during "
            "hyper-heuristic search), <i>K</i> = 15 classes, <i>N</i><sub><i>c</i></sub> is the count of class <i>c</i> in that "
            "split, and <i>I</i>(<i>y</i><sub><i>m</i></sub> = <i>c</i>) equals 1 if true and 0 otherwise."
        ),
        "internal": (
            "Executed via <code>compute_sample_weight(\"balanced\", y)</code> in <code>baseline_xgboost.py</code>, "
            "<code>optimized_xgboost.py</code>, and <code>hyper_heuristic.py</code>, Eq. (2) equalizes total class weight "
            "so ∑<sub><i>y</i><sub><i>i</i></sub>=<i>c</i></sub> <i>w</i><sub><i>i</i></sub> = <i>N</i><sub>split</sub>/15 for every class <i>c</i> "
            "and passes weights into <code>XGBClassifier.fit(..., sample_weight=sample_weights)</code>."
        ),
        "example": (
            "On <i>D</i><sub>train</sub> (<i>N</i><sub>tr</sub> = 85,251, <i>K</i> = 15), each BENIGN flow "
            "(<i>N</i><sub>0</sub> = 28,748) receives <i>w</i><sub><i>i</i></sub> = 85,251 / (15 × 28,748) = 0.1977, "
            "Web Attack - Brute Force (<i>N</i><sub>12</sub> = 882) receives 6.4438, and Heartbleed "
            "(<i>N</i><sub>8</sub> = 7) receives 811.9143."
        ),
        "purpose": (
            "Prevents abundant categories (BENIGN, DoS Hulk, PortScan, DDoS) from dominating gradient updates and forces "
            "trees to protect ultra-rare exploits without synthetic oversampling (no SMOTE/ADASYN)."
        ),
    },
    3: {
        "stix": [
            r"$F_{i,c}^{(T)} = z_0 + \sum_{t=1}^{T} \eta \, f_{t,c}(\mathbf{x}_i), \qquad c \in \{0, 1, \ldots, 14\}$",
        ],
        "docx_lines": [
            "F<sub>i,c</sub><sup>(T)</sup> = z<sub>0</sub> + ∑<sub>t=1..T</sub> η · f<sub>t,c</sub>(<b>x</b><sub>i</sub>),     c ∈ {0, 1, …, 14}",
        ],
        "where": (
            "<i>F</i><sub><i>i</i>,<i>c</i></sub><sup>(<i>T</i>)</sup> is the raw unnormalized score (margin/logit) for flow <i>i</i> and class <i>c</i>, "
            "<i>z</i><sub>0</sub> = 0.5 is the booster's initial <code>base_score</code>, <i>T</i> is the boosting-round count "
            "(<code>n_estimators</code>: 100 in Baseline, 180 in Optimized), η is the shrinkage <code>learning_rate</code> "
            "(0.10 in Baseline, 0.20 in Optimized), and <i>f</i><sub><i>t</i>,<i>c</i></sub>(<b>x</b><sub><i>i</i></sub>) is the leaf output "
            "of the <i>t</i>-th histogram tree for class <i>c</i> (depth <= <i>D</i><sub>max</sub>)."
        ),
        "internal": (
            "During inference, <b>x</b><sub><i>i</i></sub> traverses all <i>T</i> trees dedicated to class <i>c</i> "
            "(1,500 total trees in Baseline; 2,700 in Optimized). Each tree returns a leaf value scaled by η, and summing "
            "across <i>t</i> = 1,…,<i>T</i> plus <i>z</i><sub>0</sub> = 0.5 yields the 15-element logit vector."
        ),
        "example": (
            "Passing a held-out Web Attack - Brute Force test flow through the 2,700 trees of Optimized XGBoost yields "
            "raw margins <i>F</i><sub><i>i</i>,12</sub><sup>(180)</sup> = +4.747 for Brute Force, -3.642 for XSS, "
            "-3.706 for BENIGN, and between -6.080 and -4.114 for the remaining 12 classes."
        ),
        "purpose": (
            "Captures non-linear interactions across 68 flow telemetry features by aggregating compact corrective trees per attack family."
        ),
    },
    4: {
        "stix": [
            r"$\hat{p}_{i,c} = \frac{\exp(F_{i,c}^{(T)})}{\sum_{k=0}^{14} \exp(F_{i,k}^{(T)})}, \qquad \sum_{c=0}^{14} \hat{p}_{i,c} = 1$",
        ],
        "docx_lines": [
            "p̂<sub>i,c</sub> = exp(F<sub>i,c</sub><sup>(T)</sup>) / ∑<sub>k=0..14</sub> exp(F<sub>i,k</sub><sup>(T)</sup>),     ∑<sub>c=0..14</sub> p̂<sub>i,c</sub> = 1",
        ],
        "where": (
            "<i>p̂</i><sub><i>i</i>,<i>c</i></sub> ∈ (0, 1) is the predicted probability that flow <i>i</i> belongs to class <i>c</i>, "
            "and <i>F</i><sub><i>i</i>,<i>k</i></sub><sup>(<i>T</i>)</sup> is the raw margin of class <i>k</i> from Eq. (3)."
        ),
        "internal": (
            "Calling <code>model.predict_proba</code> invokes XGBoost's <code>multi:softprob</code> head, exponentiating "
            "all 15 raw class margins and normalizing by their sum to form a valid 15-class probability distribution."
        ),
        "example": (
            "For the Brute Force margins above, exp(4.747) = 115.238, exp(−3.642) = 0.0262, and exp(−3.706) = 0.0246; "
            "dividing by ∑<sub><i>k</i>=0..14</sub> exp(<i>F</i><sub><i>i</i>,<i>k</i></sub><sup>(180)</sup>) ≈ 115.378 yields "
            "<i>p̂</i><sub><i>i</i>,12</sub> = 0.99879 (Brute Force), 0.00023 (XSS), and 0.00021 (BENIGN)."
        ),
        "purpose": (
            "Produces calibrated per-class probabilities required for cross-entropy training and confidence-ranked SOC alerting."
        ),
    },
    5: {
        "stix": [
            r"$\hat{y}_i = \arg\max_{c \in \{0, 1, \ldots, 14\}} \hat{p}_{i,c}$",
        ],
        "docx_lines": [
            "ŷ<sub>i</sub> = arg max<sub>c ∈ {0, 1, …, 14}</sub> p̂<sub>i,c</sub>",
        ],
        "where": (
            "<i>ŷ</i><sub><i>i</i></sub> ∈ {0,…,14} is the predicted integer class index for flow <i>i</i>, decoded back "
            "to its attack category string via <i>E</i><sup>−1</sup>(<i>ŷ</i><sub><i>i</i></sub>)."
        ),
        "internal": (
            "Executed via <code>np.argmax(y_proba, axis=1)</code> in <code>model_evaluation.py</code> and "
            "<code>int(np.argmax(probs))</code> in <code>predict.py</code> to select the highest-probability class."
        ),
        "example": (
            "Because <i>p̂</i><sub><i>i</i>,12</sub> = 0.99879 is largest across all 15 classes, "
            "<i>ŷ</i><sub><i>i</i></sub> = 12, which decodes to <code>\"Web Attack - Brute Force\"</code>."
        ),
        "purpose": (
            "Converts continuous 15-class probabilities into a single deterministic traffic label for alert routing and evaluation."
        ),
    },
    6: {
        "stix": [
            r"$\mathcal{J}_{\mathrm{train}} = -\sum_{i=1}^{N_{\mathrm{split}}} w_i \sum_{c=0}^{14} y_{i,c} \ln(\hat{p}_{i,c})$",
            r"$+\ \sum_{t=1}^{T}\sum_{c=0}^{14} \left[\gamma L_{t,c} + \alpha \sum_{l=1}^{L_{t,c}} |q_{t,c,l}| + \frac{\lambda}{2} \sum_{l=1}^{L_{t,c}} q_{t,c,l}^2\right]$",
        ],
        "docx_lines": [
            "J<sub>train</sub> = −∑<sub>i=1..N<sub>split</sub></sub> w<sub>i</sub> ∑<sub>c=0..14</sub> y<sub>i,c</sub> ln(p̂<sub>i,c</sub>) + ∑<sub>t=1..T</sub>∑<sub>c=0..14</sub> [ γ L<sub>t,c</sub> + α ∑<sub>l</sub> |q<sub>t,c,l</sub>| + (λ/2) ∑<sub>l</sub> q<sub>t,c,l</sub><sup>2</sup> ]",
        ],
        "where": (
            "<i>N</i><sub>split</sub> is training size (85,251 full train or 20,415 search), <i>w</i><sub><i>i</i></sub> is from Eq. (2), "
            "<i>y</i><sub><i>i</i>,<i>c</i></sub> ∈ {0,1} is the one-hot target indicator, <i>L</i><sub><i>t</i>,<i>c</i></sub> is the leaf count "
            "of tree <i>f</i><sub><i>t</i>,<i>c</i></sub>, <i>q</i><sub><i>t</i>,<i>c</i>,<i>l</i></sub> is the <i>l</i>-th leaf score, "
            "γ (<code>gamma</code>) is split penalty, and α, λ (<code>reg_alpha</code>, <code>reg_lambda</code>) are L1/L2 penalties; "
            "child nodes also enforce weighted Hessian sum >= <i>m</i><sub>min</sub> (<code>min_child_weight</code>)."
        ),
        "internal": (
            "<code>XGBClassifier.fit</code> uses <code>eval_metric=\"mlogloss\"</code> internally while minimizing Eq. (6) "
            "using histogram-binned gradient statistics (<code>tree_method=\"hist\"</code>) with row sampling <i>r</i><sub>sub</sub> "
            "and column sampling <i>r</i><sub>col</sub>."
        ),
        "example": (
            "A training Heartbleed flow (<i>w</i><sub><i>i</i></sub> = 811.9143) at <i>p̂</i><sub><i>i</i>,8</sub> = 0.90 incurs "
            "weighted loss −811.9143 ln(0.90) = 85.54 vs. 0.021 for a BENIGN flow (<i>w</i><sub><i>i</i></sub> = 0.1977), while "
            "Optimized α = 0.1 and λ = 2.0 shrink extreme leaf weights."
        ),
        "purpose": (
            "Forces tree splits to protect rare attacks while regularizing leaf magnitudes against overfitting noisy telemetry."
        ),
    },
    7: {
        "stix": [
            r"$\mathcal{L}_{\mathrm{test}} = -\frac{1}{N_{\mathrm{te}}} \sum_{i=1}^{N_{\mathrm{te}}} \sum_{c=0}^{14} y_{i,c} \ln(\tilde{p}_{i,c})$",
            r"$\tilde{p}_{i,c} = \frac{\mathrm{clip}(\hat{p}_{i,c},\ \epsilon,\ 1-\epsilon)}{\sum_{k=0}^{14} \mathrm{clip}(\hat{p}_{i,k},\ \epsilon,\ 1-\epsilon)}, \quad \epsilon = 10^{-7}$",
        ],
        "docx_lines": [
            "L<sub>test</sub> = −(1 / N<sub>te</sub>) ∑<sub>i=1..N<sub>te</sub></sub> ∑<sub>c=0..14</sub> y<sub>i,c</sub> ln(p̃<sub>i,c</sub>),     p̃<sub>i,c</sub> = clip(p̂<sub>i,c</sub>, ε, 1−ε) / ∑<sub>k</sub> clip(p̂<sub>i,k</sub>, ε, 1−ε),   ε = 10<sup>−7</sup>",
        ],
        "where": (
            "<i>N</i><sub>te</sub> = 28,418 is the untouched test count, ε = 10<sup>−7</sup> is the clipping bound, "
            "<code>clip</code>(<i>p</i>, ε, 1−ε) = min(max(<i>p</i>, ε), 1−ε), and <i>p̃</i><sub><i>i</i>,<i>c</i></sub> is the "
            "row-normalized clipped probability computed by <code>sklearn.metrics.log_loss</code>."
        ),
        "internal": (
            "Distinct from training Eq. (6), <code>model_evaluation.py</code> uses no sample weights or regularization penalties: "
            "<code>np.clip(y_proba, 1e-7, 1.0 - 1e-7)</code> avoids ln(0) before averaging uniformly across all 28,418 test flows."
        ),
        "example": (
            "A correctly classified BENIGN test flow with <i>p̂</i><sub><i>i</i>,0</sub> = 0.966152 contributes "
            "−ln(0.966152) = 0.0344; averaging over <i>D</i><sub>test</sub> yields 0.025094 (Baseline) and 0.028308 (Optimized)."
        ),
        "purpose": (
            "Measures true probability calibration across the unweighted empirical test distribution without numerical underflow."
        ),
    },
    8: {
        "stix": [
            r"$\boldsymbol{\theta} = (\eta,\ D_{\max},\ T,\ r_{\mathrm{sub}},\ r_{\mathrm{col}},\ m_{\min},\ \gamma,\ \alpha,\ \lambda) \in \Theta = \prod_{j=1}^{9} \mathcal{P}_j$",
            r"$|\Theta| = 5^4 \times 4^5 = 640{,}000$",
        ],
        "docx_lines": [
            "<b>θ</b> = (η, D<sub>max</sub>, T, r<sub>sub</sub>, r<sub>col</sub>, m<sub>min</sub>, γ, α, λ) ∈ Θ = ∏<sub>j=1..9</sub> P<sub>j</sub>,     |Θ| = 5<sup>4</sup> × 4<sup>5</sup> = 640,000",
        ],
        "where": (
            "θ<sub>1</sub>,…,θ<sub>9</sub> correspond to <code>learning_rate</code> (η), <code>max_depth</code> (<i>D</i><sub>max</sub>), "
            "<code>n_estimators</code> (<i>T</i>), <code>subsample</code> (<i>r</i><sub>sub</sub>), <code>colsample_bytree</code> (<i>r</i><sub>col</sub>), "
            "<code>min_child_weight</code> (<i>m</i><sub>min</sub>), <code>gamma</code> (γ), <code>reg_alpha</code> (α), and "
            "<code>reg_lambda</code> (λ); P<sub><i>j</i></sub> are their discrete candidate sets (Table IV), initialized at "
            "<b>θ</b><sup>(0)</sup> = (0.10, 6, 100, 0.80, 0.80, 1, 0.00, 0.00, 1.00)."
        ),
        "internal": (
            "Each candidate in <code>hyper_heuristic.py</code> is represented as a 9-key dictionary drawn from "
            "<code>PARAM_SPACE</code> while fixing <code>objective=\"multi:softprob\"</code>, <code>num_class=15</code>, "
            "<code>tree_method=\"hist\"</code>, and <code>random_state=42</code>."
        ),
        "example": (
            "Starting at <b>θ</b><sup>(0)</sup>, search explores the 640,000-configuration space and selects "
            "<b>θ</b>* = (0.20, 7, 180, 0.80, 0.80, 5, 0.00, 0.10, 2.00) at Iteration 10."
        ),
        "purpose": (
            "Bounds continuous-and-integer XGBoost hyperparameter tuning into a reproducible discrete domain searchable within 2 vCPUs."
        ),
    },
    9: {
        "stix": [
            r"$\theta_j^{\prime} = u_j \sim \mathrm{Uniform}(\mathcal{P}_j)\ \ \mathrm{if}\ j \in \mathcal{I}_k,\ \ \ \mathrm{else}\ \ \theta_j^* \quad (j=1,\ldots,9)$",
            r"$\mathcal{I}_1=\{1,8,9\}\ (H_1),\qquad \mathcal{I}_2=\{2,3,6,7\}\ (H_2)$",
            r"$\mathcal{I}_3=\{4,5\}\ (H_3),\qquad\quad \mathcal{I}_4=\{1,2,\ldots,9\}\ (H_4)$",
        ],
        "docx_lines": [
            "θ<sub>j</sub>′ = u<sub>j</sub> ~ Uniform(P<sub>j</sub>) if j ∈ I<sub>k</sub>, else θ<sub>j</sub>*   (j = 1,…,9)",
            "I<sub>1</sub>={1,8,9} (H1),   I<sub>2</sub>={2,3,6,7} (H2),   I<sub>3</sub>={4,5} (H3),   I<sub>4</sub>={1,…,9} (H4)",
        ],
        "where": (
            "θ<sub><i>j</i></sub>′ is the <i>j</i>-th coordinate of candidate <b>θ</b>′ = <i>H</i><sub><i>k</i></sub>(<b>θ</b>*), "
            "<i>u</i><sub><i>j</i></sub> ~ Uniform(<i>P</i><sub><i>j</i></sub>) denotes <code>random.choice(PARAM_SPACE[key])</code>, "
            "<i>I</i><sub>1</sub> (<i>H</i><sub>1</sub>: Learning Rate &amp; Regularization) perturbs (η, α, λ), "
            "<i>I</i><sub>2</sub> (<i>H</i><sub>2</sub>: Tree Complexity &amp; Pruning) perturbs (<i>D</i><sub>max</sub>, <i>T</i>, <i>m</i><sub>min</sub>, γ), "
            "<i>I</i><sub>3</sub> (<i>H</i><sub>3</sub>: Sampling) perturbs (<i>r</i><sub>sub</sub>, <i>r</i><sub>col</sub>), and "
            "<i>I</i><sub>4</sub> (<i>H</i><sub>4</sub>: Global Exploration) resamples all nine parameters."
        ),
        "internal": (
            "Rather than evolutionary crossover or swarm velocity rules, functions <code>heuristic_h1_learning_and_reg</code> through "
            "<code>heuristic_h4_global_perturbation</code> copy <code>best_params</code> and uniformly draw new choices only for keys in <i>I</i><sub><i>k</i></sub>."
        ),
        "example": (
            "From Iteration 5 incumbent (0.10, 7, 180, 0.80, 0.80, 5, 0.00, 0.00, 1.00), applying <i>H</i><sub>1</sub> "
            "(<i>I</i><sub>1</sub> = {1,8,9}) freezes tree/sampling keys and draws (η, α, λ) = (0.20, 0.10, 2.00) at Iteration 10."
        ),
        "purpose": (
            "Separates tuning into specialized subspaces—step/regularization, tree topology, sampling variance, and global restart—for rapid 12-step search."
        ),
    },
    10: {
        "stix": [
            r"$k_m = m\ (1\leq m\leq 4),\quad k_m \sim \mathrm{Uniform}\{1,2,3,4\}\ (5\leq m\leq 12)$",
            r"$\boldsymbol{\theta}^{(m)} = H_{k_m}(\boldsymbol{\theta}^*);\quad (\boldsymbol{\theta}^*, s^*) \leftarrow (\boldsymbol{\theta}^{(m)}, s^{(m)})\ \mathrm{if}\ s^{(m)} > s^*$",
        ],
        "docx_lines": [
            "k<sub>m</sub> = m (1 ≤ m ≤ 4),   k<sub>m</sub> ~ Uniform{1,2,3,4} (5 ≤ m ≤ 12);   <b>θ</b><sup>(m)</sup> = H<sub>k<sub>m</sub></sub>(<b>θ</b>*)",
            "(<b>θ</b>*, s*) ← (<b>θ</b><sup>(m)</sup>, s<sup>(m)</sup>) if s<sup>(m)</sup> > s*, else unchanged",
        ],
        "where": (
            "<i>m</i> ∈ {1,…,12} is the iteration index, <i>k</i><sub><i>m</i></sub> ∈ {1,2,3,4} selects operator <i>H</i><sub><i>k</i><sub><i>m</i></sub></sub>, "
            "<i>s</i><sup>(<i>m</i>)</sup> = F1<sub>macro</sub>(<b>θ</b><sup>(<i>m</i>)</sup>) is validation fitness on <i>D</i><sub>val</sub> (28,417 flows) "
            "after training on <i>D</i><sub>search</sub> (20,415 rows, max 2,000/class), and <i>s</i>* is best-so-far score initialized at 0.885834."
        ),
        "internal": (
            "In <code>run_hyper_heuristic_optimization</code>, <code>h_idx = i if i &lt; 4 else random.randint(0, 3)</code> "
            "executes <i>H</i><sub>1</sub>–<i>H</i><sub>4</sub> once in iterations 1–4 and picks uniformly thereafter; candidates train on "
            "<i>D</i><sub>search</sub> with balanced weights Eq. (2) and update <b>θ</b>* strictly when <i>s</i><sup>(<i>m</i>)</sup> &gt; <i>s</i>*."
        ),
        "example": (
            "Iterations 1–4 scored 0.8056–0.8651 <= 0.885834 (rejected); Iteration 5 (<i>k</i><sub>5</sub> = 2, <i>H</i><sub>2</sub>) "
            "reached 0.895212 &gt; 0.885834 (accepted), and Iteration 10 (<i>k</i><sub>10</sub> = 1, <i>H</i><sub>1</sub>) peaked at 0.905378 (final <b>θ</b>*)."
        ),
        "purpose": (
            "Balances guaranteed operator coverage with randomized elitist hill-climbing while keeping <i>D</i><sub>test</sub> strictly isolated."
        ),
    },
    11: {
        "stix": [
            r"$\mathrm{F1}_{\mathrm{macro}}(\boldsymbol{\theta}) = \frac{1}{15} \sum_{c=0}^{14} \mathrm{F1}_c, \quad \mathrm{F1}_c = \frac{2\,\mathrm{TP}_c}{2\,\mathrm{TP}_c + \mathrm{FP}_c + \mathrm{FN}_c}$",
            r"$(\mathrm{F1}_c = 0\ \ \mathrm{if}\ \ 2\,\mathrm{TP}_c + \mathrm{FP}_c + \mathrm{FN}_c = 0)$",
        ],
        "docx_lines": [
            "F1<sub>macro</sub>(<b>θ</b>) = (1 / 15) ∑<sub>c=0..14</sub> F1<sub>c</sub>,     F1<sub>c</sub> = 2·TP<sub>c</sub> / (2·TP<sub>c</sub> + FP<sub>c</sub> + FN<sub>c</sub>)  [0 if denom = 0]",
        ],
        "where": (
            "TP<sub><i>c</i></sub>, FP<sub><i>c</i></sub>, FN<sub><i>c</i></sub> are true positives, false positives, and false negatives for class <i>c</i> "
            "on <i>D</i><sub>val</sub> (28,417 flows); the zero-denominator branch enforces <code>zero_division=0</code> "
            "(equivalently F1<sub><i>c</i></sub> = 2<i>P</i><sub><i>c</i></sub><i>R</i><sub><i>c</i></sub>/(<i>P</i><sub><i>c</i></sub>+<i>R</i><sub><i>c</i></sub>))."
        ),
        "internal": (
            "<code>evaluate_candidate</code> in <code>hyper_heuristic.py</code> executes <code>clf.predict(X_val)</code> and calls "
            "<code>f1_score(y_val, preds, average=\"macro\", zero_division=0)</code>, giving each class an equal 1/15 (6.67%) weight."
        ),
        "example": (
            "In a 3-class slice with F1<sub>BENIGN</sub> = 0.996, F1<sub>Bot</sub> = 0.960, and F1<sub>XSS</sub> = 0.440, "
            "Macro F1 = (0.996 + 0.960 + 0.440)/3 = 0.7987. Across all 15 validation classes, fitness rose from 0.885834 to 0.905378."
        ),
        "purpose": (
            "Prevents majority traffic (BENIGN: 9,583 val rows; DoS Hulk/PortScan/DDoS: 4,000 each) from masking poor detection on rare attacks."
        ),
    },
    12: {
        "stix": [
            r"$x_j = \mathrm{float32}(u_{s_j})\ \mathrm{if\ finite,\ else}\ \mathrm{median}_{\mathrm{train}}(s_j)\ \ (j=1,\ldots,68)$",
            r"$P_{\mathrm{attack}}(\mathbf{x}) = 1 - \hat{p}_0, \qquad z_j = \frac{x_j - \mathrm{median}_{\mathrm{train}}(s_j)}{\max(\mathrm{std}_{\mathrm{train}}(s_j),\ 10^{-9})}$",
        ],
        "docx_lines": [
            "x<sub>j</sub> = float32(u<sub>s<sub>j</sub></sub>) if finite, else median<sub>train</sub>(s<sub>j</sub>)   (j = 1,…,68)",
            "P<sub>attack</sub>(<b>x</b>) = 1 − p̂<sub>0</sub>,     z<sub>j</sub> = (x<sub>j</sub> − median<sub>train</sub>(s<sub>j</sub>)) / max(std<sub>train</sub>(s<sub>j</sub>), 10<sup>−9</sup>)",
        ],
        "where": (
            "<i>u</i><sub><i>s</i><sub><i>j</i></sub></sub> is raw input for selected feature <i>s</i><sub><i>j</i></sub> ∈ <i>S</i>, "
            "median<sub>train</sub>(<i>s</i><sub><i>j</i></sub>) and std<sub>train</sub>(<i>s</i><sub><i>j</i></sub>) are precomputed training statistics "
            "(<code>feature_schema.json</code>), <i>p̂</i><sub>0</sub> is BENIGN probability from Eq. (4), "
            "<i>P</i><sub>attack</sub>(<b>x</b>) is total probability across all 14 attacks, and <i>z</i><sub><i>j</i></sub> is the anomaly signal for the top-10 gain features."
        ),
        "internal": (
            "<code>prepare_single_flow_array</code> (<code>preprocess_service.py</code>) validates finiteness (imputing missing fields from training medians "
            "in single-flow mode; batch CSV mode <code>prepare_batch_csv</code> drops non-finite rows), then <code>predict_single</code> (<code>predict.py</code>) "
            "evaluates Eqs. (3)–(5), <i>P</i><sub>attack</sub>, and <code>key_signals</code>."
        ),
        "example": (
            "For BENIGN test flow #0, Eqs. (3)–(5) yield <i>F</i><sub>0</sub><sup>(180)</sup> = +2.0924, <i>p̂</i><sub>0</sub> = 0.966152, "
            "<i>P</i><sub>attack</sub> = 0.033848, <i>ŷ</i> = 0 (BENIGN), and top feature <i>Bwd Packet Length Max</i> (282.0 vs. median 74.0, "
            "std 3054.082) gives <i>z</i> = +0.0681."
        ),
        "purpose": (
            "Guarantees exact feature alignment between offline training and live REST inference while outputting actionable attack categories and risk deviations."
        ),
    },
    13: {
        "stix": [
            r"$\mathrm{Accuracy} = \frac{1}{N_{\mathrm{te}}} \sum_{i=1}^{N_{\mathrm{te}}} \mathbb{I}(\hat{y}_i = y_i), \quad \mathrm{Weighted\ F1} = \sum_{c=0}^{14} \frac{n_c}{N_{\mathrm{te}}} \mathrm{F1}_c$",
            r"$P_c = \frac{\mathrm{TP}_c}{\mathrm{TP}_c + \mathrm{FP}_c}, \qquad R_c = \frac{\mathrm{TP}_c}{\mathrm{TP}_c + \mathrm{FN}_c}$",
        ],
        "docx_lines": [
            "Accuracy = (1 / N<sub>te</sub>) ∑<sub>i=1..N<sub>te</sub></sub> I(ŷ<sub>i</sub> = y<sub>i</sub>),     Weighted F1 = ∑<sub>c=0..14</sub> (n<sub>c</sub> / N<sub>te</sub>) · F1<sub>c</sub>",
            "P<sub>c</sub> = TP<sub>c</sub> / (TP<sub>c</sub> + FP<sub>c</sub>),     R<sub>c</sub> = TP<sub>c</sub> / (TP<sub>c</sub> + FN<sub>c</sub>)",
        ],
        "where": (
            "<i>n</i><sub><i>c</i></sub> is the test-set support of class <i>c</i> (∑<sub><i>c</i></sub> <i>n</i><sub><i>c</i></sub> = <i>N</i><sub>te</sub> = 28,418), "
            "<i>ŷ</i><sub><i>i</i></sub> is from Eq. (5), and F1<sub><i>c</i></sub> / Macro F1 match Eq. (11) computed on <i>D</i><sub>test</sub>."
        ),
        "internal": (
            "<code>evaluate_multiclass_model</code> (<code>model_evaluation.py</code>) computes all test metrics once after final training "
            "using scikit-learn's <code>accuracy_score</code>, <code>precision_score</code>, <code>recall_score</code>, "
            "<code>f1_score</code>, and <code>classification_report</code> with <code>zero_division=0</code>."
        ),
        "example": (
            "With 229 total errors across 28,418 test flows, Optimized XGBoost obtains Accuracy = (28,418 - 229)/28,418 = 0.991942, "
            "Weighted F1 = 0.991961, and Macro F1 = 0.927987."
        ),
        "purpose": (
            "Pairs unweighted Macro F1 (rare-class sensitivity) with support-weighted F1 and accuracy to reveal boundary trade-offs honestly."
        ),
    },
}


def render_stix_equation_images():
    EQ_CACHE.mkdir(parents=True, exist_ok=True)
    plt.rcParams["mathtext.fontset"] = "stix"
    plt.rcParams["font.family"] = "STIXGeneral"
    paths = {}
    for eq_num, spec in EQUATIONS.items():
        lines = spec["stix"]
        fig_h = 0.36 * len(lines) + 0.08
        fig = plt.figure(figsize=(3.1, fig_h), dpi=300)
        for l_i, line in enumerate(lines):
            y = 1.0 - (l_i + 0.5) / len(lines)
            fig.text(0.5, y, line, ha="center", va="center", fontsize=8.4)
        out_path = EQ_CACHE / f"eq_{eq_num:02d}.png"
        fig.savefig(out_path, bbox_inches="tight", pad_inches=0.02, facecolor="white")
        plt.close(fig)
        paths[eq_num] = out_path
    return paths


def to_reportlab_html(markup: str) -> str:
    s = markup
    s = s.replace("<code>", '<font name="LiberationMono" size="8.0">').replace("</code>", "</font>")
    s = s.replace("<sup>", "<super>").replace("</sup>", "</super>")
    # Only characters missing from LiberationSerif (∈, ℝ, and combining marks) need DejaVuSerif
    for cluster in ("p\u0302", "p\u0303", "x\u0304", "y\u0302", "ŷ", "∈", "ℝ"):
        s = s.replace(cluster, f'<font name="DejaVuSerif">{cluster}</font>')
    return s


def add_rich_runs_docx(paragraph, markup: str, base_size: float = 9.2, base_italic: bool = False):
    token_re = re.compile(r"(</?(?:b|i|code|sub|sup)>)")
    bold = False
    italic = base_italic
    code = False
    sub = False
    sup = False
    parts = token_re.split(markup)
    for part in parts:
        if not part:
            continue
        if part == "<b>":
            bold = True
        elif part == "</b>":
            bold = False
        elif part == "<i>":
            italic = True
        elif part == "</i>":
            italic = base_italic
        elif part == "<code>":
            code = True
        elif part == "</code>":
            code = False
        elif part == "<sub>":
            sub = True
        elif part == "</sub>":
            sub = False
        elif part == "<sup>":
            sup = True
        elif part == "</sup>":
            sup = False
        else:
            txt = part.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
            run = paragraph.add_run(txt)
            run.font.name = "Courier New" if code else "Times New Roman"
            run.font.size = Pt(base_size - 0.8 if code else base_size)
            run.bold = bold
            run.italic = italic and not code
            if sub:
                run.font.subscript = True
            if sup:
                run.font.superscript = True


# ==============================================================================
# PART 1: BUILD EDITABLE WORD DOCUMENT (.docx)
# ==============================================================================
def set_section_columns(section, num_cols: int, space_twips: int = 360):
    sectPr = section._sectPr
    for child in list(sectPr):
        if child.tag == qn("w:cols"):
            sectPr.remove(child)
    cols = OxmlElement("w:cols")
    cols.set(qn("w:num"), str(num_cols))
    cols.set(qn("w:space"), str(space_twips))
    sectPr.append(cols)


def style_word_table(table, col_widths_in=None, font_pt=8.0, header_bg="1B365D"):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)
    for r_idx, row in enumerate(table.rows):
        is_header = (r_idx == 0)
        is_total = (r_idx == len(table.rows) - 1 and any(k in row.cells[0].text for k in ("Total", "Macro Average")))
        for c_idx, cell in enumerate(row.cells):
            if col_widths_in and c_idx < len(col_widths_in):
                cell.width = Inches(col_widths_in[c_idx])
            if is_header:
                shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{header_bg}"/>')
                cell._tc.get_or_add_tcPr().append(shading)
            elif is_total or r_idx % 2 == 0:
                fill = "E2E8F0" if is_total else "F8FAFC"
                shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>')
                cell._tc.get_or_add_tcPr().append(shading)
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(1.5)
                p.paragraph_format.space_after = Pt(1.5)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.CENTER
                for run in p.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(font_pt)
                    if is_header:
                        run.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
                    elif is_total:
                        run.bold = True


def build_docx():
    doc = Document()

    # Configure page setup (US Letter, 0.65 in margins)
    sec0 = doc.sections[0]
    sec0.page_width = Inches(8.5)
    sec0.page_height = Inches(11.0)
    sec0.top_margin = Inches(0.65)
    sec0.bottom_margin = Inches(0.65)
    sec0.left_margin = Inches(0.65)
    sec0.right_margin = Inches(0.65)
    set_section_columns(sec0, 1)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(9.5)

    def add_p(text, size=9.5, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
              before=0, after=4, color=(0, 0, 0)):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.12
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        r.font.color.rgb = RGBColor(*color)
        return p

    def add_h1(text):
        return add_p(text, size=10.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=8, after=4, color=(27, 54, 93))

    def add_h2(text):
        return add_p(text, size=9.8, bold=True, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT, before=6, after=2)

    def add_eq(eq_text, num_str):
        p = add_p(f"{eq_text}        {num_str}", size=9.2, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=3, after=4)
        return p

    def add_fig(fig_name, caption, width_in=3.3):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.add_run().add_picture(str(FIG_DIR / f"{fig_name}.png"), width=Inches(width_in))
        add_p(caption, size=8.3, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=1, after=5)

    def add_tbl(data, caption, widths=None, font_pt=7.8):
        add_p(caption, size=8.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=5, after=2)
        t = doc.add_table(rows=len(data), cols=len(data[0]))
        for r_i, row in enumerate(data):
            for c_i, val in enumerate(row):
                t.cell(r_i, c_i).text = str(val)
        style_word_table(t, widths, font_pt=font_pt)
        add_p("", size=4, before=0, after=2)

    # Single-column Title & Author Block
    add_p(TITLE, size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=2, after=6)
    add_p(AUTHORS, size=10.5, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=2)
    add_p(AFFILIATION, size=9.0, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=1)
    add_p(EMAILS, size=8.8, italic=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=8)

    # Switch to 2-column IEEE body
    sec_body = doc.add_section(WD_SECTION.CONTINUOUS)
    sec_body.top_margin = Inches(0.65)
    sec_body.bottom_margin = Inches(0.65)
    sec_body.left_margin = Inches(0.65)
    sec_body.right_margin = Inches(0.65)
    set_section_columns(sec_body, 2, 320)

    # Abstract & Index Terms
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs.paragraph_format.space_after = Pt(4)
    p_abs.paragraph_format.line_spacing = 1.1
    r1 = p_abs.add_run("Abstract—")
    r1.bold = True; r1.italic = True; r1.font.name = "Times New Roman"; r1.font.size = Pt(9.0)
    r2 = p_abs.add_run(ABSTRACT_TEXT)
    r2.bold = True; r2.font.name = "Times New Roman"; r2.font.size = Pt(9.0)

    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_after = Pt(6)
    rk1 = p_kw.add_run("Index Terms—")
    rk1.bold = True; rk1.italic = True; rk1.font.name = "Times New Roman"; rk1.font.size = Pt(9.0)
    rk2 = p_kw.add_run(KEYWORDS_TEXT)
    rk2.bold = True; rk2.font.name = "Times New Roman"; rk2.font.size = Pt(9.0)

    # I. INTRODUCTION
    add_h1("I. INTRODUCTION")
    add_p(
        "The expansion of cloud-hosted web applications, APIs, and distributed enterprise services has widened the "
        "attack surface exposed to automated reconnaissance, application-layer exploits, credential stuffing, and "
        "denial-of-service campaigns [9], [10]. Traditional signature-based intrusion detection systems (IDS) match "
        "known byte sequences or static rule sets, leaving organizations vulnerable to zero-day variants, encrypted "
        "transport patterns, and polymorphic payloads. Consequently, supervised machine learning models operating on "
        "bidirectional network flow telemetry have become central to modern Security Operations Center (SOC) "
        "architectures [1], [10]."
    )
    add_p(
        "Among tabular classifiers, gradient boosted decision trees—and specifically eXtreme Gradient Boosting "
        "(XGBoost) [2]—deliver strong discriminative accuracy through histogram-based split acceleration, sparsity-aware "
        "branching, and explicit L1/L2 leaf-weight regularization [3], [11]. In real-world intrusion benchmarks such as "
        "CICIDS2017 [1], however, default configurations suffer from two coupled challenges: (1) extreme multiclass "
        "skew, where benign traffic and volumetric DoS floods outnumber rare exploits (Heartbleed, Web Attack – Sql "
        "Injection, Infiltration, Web Attack – XSS) by up to five orders of magnitude [6], [14]; and (2) coupled "
        "hyperparameter sensitivity across learning rate, tree depth, ensemble size, pruning penalties, and stochastic "
        "subsampling [13], [16]."
    )
    add_p(
        "As a preliminary exploratory study prior to this work, we evaluated a binary (BENIGN vs. ATTACK) XGBoost and "
        "hyper-heuristic pipeline over a three-file CICIDS2017 subset (565,018 deduplicated flows), achieving 99.94% "
        "accuracy and 0.9987 binary F1. However, collapsing all attacks into a single malicious label conceals critical "
        "per-attack separation difficulties—especially among concurrent HTTP web attacks—that SOC analysts must resolve "
        "for targeted incident response."
    )
    add_p(
        "To overcome these limitations, this research designs and validates an end-to-end 15-class CICIDS2017 intrusion "
        "detection framework incorporating: (i) memory-bounded chunked streaming across all eight official captures "
        "(2,830,743 raw rows; 2,621,364 cleaned flows) within 4.0 GiB RAM; (ii) zero-leakage stratified 60/20/20 "
        "partitioning with training-only variance filtering (78 to 68 active features); (iii) inverse-frequency "
        "balanced sample weighting without synthetic oversampling; (iv) a four-operator selection hyper-heuristic "
        "(H1–H4) optimizing Validation Macro F1 over 640,000 discrete configurations; and (v) transparent test-set "
        "auditing alongside live FastAPI/React deployment sustaining 47,408 flows/s throughput."
    )

    # II. RELATED WORK
    add_h1("II. RELATED WORK")
    add_h2("A. Machine Learning and Gradient Boosting for NIDS")
    add_p(
        "Comprehensive surveys by Ahmad et al. [10] and Kilincer et al. [9] establish that tree-based ensembles "
        "consistently rival or outperform deep neural models on tabular flow benchmarks while offering substantially "
        "lower compute overhead and interpretable gain rankings. Building on Friedman's gradient boosting machine [3], "
        "Chen and Guestrin's XGBoost [2] introduced second-order Taylor approximations and regularized leaf penalties, "
        "and Dhaliwal et al. [11] demonstrated its effectiveness for network intrusion classification."
    )
    add_h2("B. CICIDS2017 Dataset Characterization and Imbalance")
    add_p(
        "Sharafaldin et al. [1] generated CICIDS2017 across five days covering 14 attack categories. Panigrahi and "
        "Borah [6] later highlighted severe class imbalance, infinite/NaN artifacts, and duplicate rows, while Engelen "
        "et al. [7] and Rosay et al. [8] analyzed flow-extraction and labeling subtleties in CICFlowMeter captures. "
        "To mitigate extreme class skewness, He and Garcia [14] contrasted algorithmic cost-sensitive weighting against "
        "synthetic oversampling like SMOTE [15], noting that weighting preserves authentic empirical flow distributions."
    )
    add_h2("C. Hyperparameter Optimization and Hyper-Heuristics")
    add_p(
        "Random search improves over exhaustive grid search in high-dimensional parameter spaces [16]. Recently, swarm "
        "metaheuristics such as improved Whale Optimization [12] and hyperparameter-tuned XGBoost on CSE-CIC-IDS 2018 "
        "[13] improved IDS accuracy. Complementarily, Burke et al. [4] and Drake et al. [5] formalized selection "
        "hyper-heuristics that coordinate modular low-level perturbation operators over search subspaces. Table I "
        "contrasts prior representative work with our framework."
    )

    # Full-width section for Table I & Figure 1
    sec_w1 = doc.add_section(WD_SECTION.CONTINUOUS)
    set_section_columns(sec_w1, 1)
    add_tbl(TABLE_1, "TABLE I: Comparison of Representative Prior Work and the Proposed 15-Class Framework",
            widths=[1.25, 1.15, 1.25, 1.45, 2.1], font_pt=7.5)
    add_fig("fig1_system_architecture",
            "Fig. 1. End-to-end 15-class XGBoost network intrusion detection and selection hyper-heuristic pipeline.",
            width_in=6.9)

    sec_b2 = doc.add_section(WD_SECTION.CONTINUOUS)
    set_section_columns(sec_b2, 2, 320)

    # III. PROBLEM STATEMENT AND RESEARCH GAP
    add_h1("III. PROBLEM STATEMENT AND RESEARCH GAP")
    add_p(
        "Let D = {(x_i^raw, y_i)}_{i=1}^N denote a network flow dataset where x_i^raw in R^78 maps to y_i in {0,...,14} across "
        "K=15 CICIDS2017 classes. In the cleaned 8-file corpus (2,621,364 flows), the majority-to-minority ratio reaches "
        "2,178,503 : 11 (approx. 198,046 : 1 between BENIGN and Heartbleed). Existing IDS studies frequently exhibit "
        "three methodological gaps: (1) subset bias or binary label collapsing that hides multi-class HTTP attack "
        "confusion; (2) preprocessing leakage from fitting selectors prior to train/test splitting; and (3) unreported "
        "validation-to-test generalization gaps when coupled boosting parameters over-specialize on minority boundaries."
    )

    def add_rich_p(markup, size=9.2, before=0, after=3.5):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.12
        add_rich_runs_docx(p, markup, base_size=size)
        return p

    def add_structured_eq_docx(eq_num: int):
        spec = EQUATIONS[eq_num]
        t = doc.add_table(rows=1, cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        tblPr = t._tbl.tblPr
        borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="none"/><w:bottom w:val="none"/>'
            '<w:left w:val="none"/><w:right w:val="none"/>'
            '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
            '</w:tblBorders>'
        )
        tblPr.append(borders)
        c0, c1 = t.cell(0, 0), t.cell(0, 1)
        c0.width = Inches(3.00)
        c1.width = Inches(0.40)
        c0.text = ""
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.space_before = Pt(2)
        p0.paragraph_format.space_after = Pt(2)
        for idx_l, line in enumerate(spec["docx_lines"]):
            if idx_l > 0:
                p0 = c0.add_paragraph()
                p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p0.paragraph_format.space_before = Pt(0)
                p0.paragraph_format.space_after = Pt(2)
            add_rich_runs_docx(p0, line, base_size=8.8, base_italic=True)

        c1.text = ""
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.paragraph_format.space_before = Pt(2)
        p1.paragraph_format.space_after = Pt(2)
        r_num = p1.add_run(f"({eq_num})")
        r_num.font.name = "Times New Roman"
        r_num.font.size = Pt(9.0)

        add_rich_p(f"<b>Where:</b> {spec['where']}", size=9.1, before=2, after=2.5)
        add_rich_p(f"<b>Internal working:</b> {spec['internal']}", size=9.1, before=0, after=2.5)
        add_rich_p(f"<b>Example:</b> {spec['example']}", size=9.1, before=0, after=2.5)
        add_rich_p(f"<b>Purpose:</b> {spec['purpose']}", size=9.1, before=0, after=4.5)

    # IV. PROPOSED METHODOLOGY
    add_h1("IV. PROPOSED METHODOLOGY")
    add_h2("A. Streaming Cleaning and Stratified Minority-Preserving Sampling")
    add_p(
        "Each of the eight CICIDS2017 CSV files is downloaded sequentially and streamed in 120,000-row chunks inside "
        "4.0 GiB RAM. Headers are whitespace-trimmed, Latin-1 dash encodings normalized, features cast to float32, "
        "+/-Inf converted to NaN and dropped, and intra-chunk duplicates removed before purging temporary caches. "
        "To fit memory limits without sacrificing rare threats, 100% of all 11 minority and medium classes are kept "
        "while capping only massive categories (BENIGN at 48,000 [6,000/file]; DoS Hulk, PortScan, DDoS at 20,000 each), "
        "leaving 142,086 unique working flows after cross-chunk deduplication."
    )
    add_h2("B. Multiclass Intrusion Detection Formulation and Variance Selection")
    add_p(
        "Stratified partitioning (seed=42) creates 60% training (85,251), 20% validation (28,417), and 20% untouched "
        "test (28,418) splits. Feature selection and target encoding are fit strictly on training data:"
    )
    add_structured_eq_docx(1)

    add_h2("C. Cost-Sensitive Class Imbalance Weighting")
    add_p(
        "Rather than synthesizing artificial samples via SMOTE [15], authentic packet-flow distributions are preserved "
        "using inverse-frequency sample weights computed over each fitted training split:"
    )
    add_structured_eq_docx(2)

    add_h2("D. XGBoost Internal Multiclass Prediction Mechanism")
    add_p(
        "Both Baseline and Optimized models instantiate XGBClassifier with objective='multi:softprob', num_class=15, "
        "and tree_method='hist' [2], maintaining K=15 parallel sequences of T regression trees (15T total trees):"
    )
    add_structured_eq_docx(3)
    add_p("The 15 raw class margins are converted into multiclass probabilities via softmax:")
    add_structured_eq_docx(4)
    add_p("Final discrete class prediction selects the index with highest probability:")
    add_structured_eq_docx(5)

    add_h2("E. Multiclass Training Objective vs. Evaluation Loss")
    add_p(
        "Our implementation distinguishes the weighted regularized training objective from unweighted test evaluation loss. "
        "During training, XGBoost minimizes sample-weighted cross-entropy plus tree complexity penalties:"
    )
    add_structured_eq_docx(6)
    add_p("On the untouched test set, model_evaluation.py evaluates unweighted clipped multiclass log loss:")
    add_structured_eq_docx(7)

    add_h2("F. Selection Hyper-Heuristic Optimization Framework (H1–H4)")
    add_p(
        "To tune XGBoost without touching D_test, hyper_heuristic.py defines a nine-dimensional discrete grid Theta:"
    )
    add_structured_eq_docx(8)
    add_p("Four modular low-level operators H = {H1, H2, H3, H4} perturb designated parameter subsets of incumbent theta*:")
    add_structured_eq_docx(9)
    add_p("Over M = 12 iterations, the high-level controller runs round-robin coverage then uniform operator sampling with greedy elitist acceptance:")
    add_structured_eq_docx(10)

    # Algorithm 1 Box
    alg_tbl = doc.add_table(rows=1, cols=1)
    cell = alg_tbl.cell(0, 0)
    cell.text = "\n".join(ALGORITHM_LINES)
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8FAFC"/>')
    cell._tc.get_or_add_tcPr().append(shading)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="94A3B8"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="94A3B8"/>'
        '</w:tblBorders>'
    )
    alg_tbl._tbl.tblPr.append(borders)
    for p in cell.paragraphs:
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(1.5)
        for r in p.runs:
            r.font.name = "Courier New"
            r.font.size = Pt(7.1)

    add_p(
        "Once theta* is returned, the final Optimized model trains from scratch on full D_train (85,251 rows) using "
        "balanced weights and is evaluated once alongside Baseline XGBoost on D_test.",
        before=4, after=4
    )

    add_h2("G. Optimization Fitness Function: Validation Macro F1")
    add_p("Each candidate theta^(m) is evaluated exclusively on D_val (28,417 rows) using unweighted Macro F1:")
    add_structured_eq_docx(11)

    add_h2("H. Final Multiclass Prediction Pipeline in Production")
    add_p(
        "Fitted VarianceThreshold selector, LabelEncoder, serialized models, and training statistics (feature_schema.json) "
        "are served by a Python FastAPI service fronted by an Express/React SOC dashboard:"
    )
    add_structured_eq_docx(12)

    # V. DATASET DESCRIPTION (full width for Tables II & III)
    add_h1("V. DATASET DESCRIPTION")
    add_p(
        "All eight official CICIDS2017 capture files [1] are ingested cleanly, compressing 2,830,743 raw flows into "
        "2,621,364 valid deduplicated rows (7.40% invalid/redundant rows removed) and 142,086 stratified working rows. "
        "Tables II and III detail per-file and per-class statistics; Fig. 2 visualizes the log-scale class distribution."
    )
    add_fig("fig2_dataset_distribution",
            "Fig. 2. Log-scale comparison of cleaned corpus vs. stratified working corpus across 15 classes.",
            width_in=3.4)

    sec_w2 = doc.add_section(WD_SECTION.CONTINUOUS)
    set_section_columns(sec_w2, 1)
    add_tbl(TABLE_2, "TABLE II: Per-File Raw and Cleaned Record Breakdown Across All Eight CICIDS2017 Captures",
            widths=[2.55, 0.78, 0.82, 3.05], font_pt=7.5)
    add_tbl(TABLE_3, "TABLE III: Complete 15-Class Distribution Across Raw, Cleaned, Working, and 60/20/20 Split Partitions",
            widths=[2.1, 0.85, 0.85, 0.85, 0.85, 0.85, 0.85], font_pt=7.5)

    sec_b3 = doc.add_section(WD_SECTION.CONTINUOUS)
    set_section_columns(sec_b3, 2, 320)

    add_p(
        "Ten constant zero-variance columns identified strictly on X_train were removed: Bwd PSH Flags, Fwd URG Flags, "
        "Bwd URG Flags, CWE Flag Count, Fwd Avg Bytes/Bulk, Fwd Avg Packets/Bulk, Fwd Avg Bulk Rate, Bwd Avg Bytes/Bulk, "
        "Bwd Avg Packets/Bulk, and Bwd Avg Bulk Rate, leaving 68 active features."
    )

    # VI. EXPERIMENTAL SETUP & OPTIMIZATION RESULTS
    add_h1("VI. EXPERIMENTAL SETUP AND OPTIMIZATION")
    add_h2("A. Experimental Workspace Environment")
    add_p(
        "All preprocessing, optimization, and evaluation runs were executed in the recorded experimental workspace: "
        "Linux (x86_64), 2 vCPU cores, 4.0 GiB RAM (0 B swap), XGBoost 2.1.4, scikit-learn 1.6.1, pandas 2.2.3, "
        "and NumPy 2.1.3 under Python 3.11.2 (Python 3.12 runtime-compatible), with fixed seed=42."
    )
    add_h2("B. Hyperparameter Grid and Search Trajectory")
    add_p(
        "Table IV lists the baseline configuration, 9-parameter search grid, and best configuration theta*. Over 12 "
        "iterations totaling 74.24 s (mean 6.19 s/iter), Iteration 5 (H2) elevated Validation Macro F1 from 0.885834 "
        "to 0.895212 via deeper trees (D_max=7, T=180, m_min=5), and Iteration 10 (H1) reached the peak 0.905378 "
        "(+0.019544) by setting eta=0.20, alpha=0.10, and lambda=2.00 (Fig. 3)."
    )
    add_tbl(TABLE_4, "TABLE IV: Baseline, Search Grid (Theta), and Best Configuration (theta*)",
            widths=[1.1, 0.55, 1.2, 0.55], font_pt=7.0)
    add_fig("fig3_optimization_trajectory",
            "Fig. 3. Hyper-heuristic search trajectory (a) and operator performance summary (b).",
            width_in=3.45)

    sec_w3 = doc.add_section(WD_SECTION.CONTINUOUS)
    set_section_columns(sec_w3, 1)
    add_tbl(TABLE_5, "TABLE V: 12-Iteration Selection Hyper-Heuristic Log (Initial Val Macro F1 = 0.885834)",
            widths=[0.42, 0.42, 1.35, 2.05, 0.85, 0.85, 0.65, 0.61], font_pt=7.3)

    sec_b4 = doc.add_section(WD_SECTION.CONTINUOUS)
    set_section_columns(sec_b4, 2, 320)

    # VII. EXPERIMENTAL RESULTS
    add_h1("VII. EXPERIMENTAL RESULTS AND EVALUATION")
    add_h2("A. Evaluation Metrics")
    add_p(
        "On the untouched test set (N_te = 28,418), models are evaluated via Accuracy, Precision, Recall, F1_c and Macro F1 "
        "from Eq. (11), Support-Weighted F1, and clipped Multiclass Log Loss from Eq. (7):"
    )
    add_structured_eq_docx(13)

    add_h2("B. Overall Test Performance")
    add_p(
        "Trained on full X_train (85,251) and tested on untouched X_test (28,418), Optimized XGBoost improved Accuracy "
        "from 99.1590% to 99.1942% (+0.0352%, cutting total test errors from 239 to 229) and Weighted F1 from 0.991793 "
        "to 0.991961 (Table VI, Fig. 4). Conversely, Baseline retained slightly higher Macro F1 (0.931341 vs. 0.927987, "
        "delta -0.003354) and lower Log Loss (0.025094 vs. 0.028308). Batch inference completed in 0.599 s (47,408 flows/s)."
    )
    add_tbl(TABLE_6, "TABLE VI: Baseline vs. Optimized Test Metrics (N_te = 28,418)",
            widths=[1.35, 0.72, 0.72, 0.66], font_pt=7.3)
    add_fig("fig4_overall_comparison",
            "Fig. 4. Overall test classification metrics (a) and runtime/calibration trade-off (b).",
            width_in=3.4)

    add_h2("C. Per-Class Performance and Confusion Analysis")
    add_p(
        "Both models exceed 0.993 F1 on 10 categories, with optimization boosting Bot (+0.0059), DoS Slowhttptest "
        "(+0.0029), DoS Hulk (+0.0002), and Web Attack – Brute Force (+0.0254). However, Web Attack – XSS declined "
        "from 0.5000 to 0.4154 (-0.0846), driving the Macro F1 difference (Fig. 5, Fig. 6, Table VII). Top gain "
        "features (Fig. 7) are led by Bwd Packet Length Max (0.1054), act_data_pkt_fwd (0.0548), and Active Min (0.0540)."
    )
    add_fig("fig5_per_class_f1",
            "Fig. 5. Per-class test F1 comparison across all 15 CICIDS2017 categories.",
            width_in=3.45)
    add_fig("fig7_feature_importance",
            "Fig. 7. Top-15 split-gain features in Optimized XGBoost.",
            width_in=3.4)

    sec_w4 = doc.add_section(WD_SECTION.CONTINUOUS)
    set_section_columns(sec_w4, 1)
    add_tbl(TABLE_7, "TABLE VII: Per-Class Untouched Test Performance Across All 15 CICIDS2017 Categories",
            widths=[1.8, 0.6, 0.68, 0.68, 0.68, 0.68, 0.68, 0.68, 0.72], font_pt=7.4)
    add_fig("fig6_confusion_matrix_comparison",
            "Fig. 6. Row-normalized 15x15 confusion matrix for Optimized XGBoost (a) and Web Attack sub-matrix vs. Baseline (b).",
            width_in=6.8)

    sec_b5 = doc.add_section(WD_SECTION.CONTINUOUS)
    set_section_columns(sec_b5, 2, 320)

    # VIII. DISCUSSION
    add_h1("VIII. DISCUSSION")
    add_p(
        "Three technical factors explain why a +0.0195 Validation Macro F1 gain yielded a -0.0034 Test Macro F1 shift: "
        "(1) Search-to-full capacity mismatch: theta* was discovered on D_search (20,415 flows) and re-trained on "
        "85,251 flows with aggressive step size (eta=0.20) and depth (D_max=7), sharpening boundaries for higher-support "
        "classes; (2) Equal 1/15 macro-averaging sensitivity: the -0.0846 XSS drop weighed 6.67% of Macro F1; and "
        "(3) HTTP flow-telemetry overlap: Brute Force (n=294) and XSS (n=130) share identical port-80 Thursday traffic "
        "profiles without packet payloads [7], producing 149 mutual cross-confusions while keeping benign leakage near zero."
    )
    add_p(
        "On ultra-rare classes (Heartbleed n=2, Sql Injection n=4, Infiltration n=7), single-sample shifts cause wide "
        "precision swings. Crucially, to preserve strict test integrity, no further tuning was run after examining "
        "X_test; future optimization using larger iteration budgets, 5-fold CV, or early stopping must rely exclusively "
        "on D_val or fresh external corpora such as LYCOS-IDS2017 [8] and CSE-CIC-IDS2018 [13]."
    )

    # IX. CONCLUSION
    add_h1("IX. CONCLUSION AND FUTURE SCOPE")
    add_p(
        "This paper presented a 15-class CICIDS2017 XGBoost intrusion detection system combining 4 GiB streaming "
        "cleaning, zero-leakage train-only variance selection (78 to 68 features), inverse-frequency sample weighting, "
        "and H1–H4 selection hyper-heuristics. Optimization raised Validation Macro F1 to 0.9054 and achieved 99.19% "
        "test accuracy, 0.9920 weighted F1, >=0.99 F1 on 10 classes, and 47,408 flows/s inference speed while transparently "
        "documenting the Brute Force/XSS boundary trade-off. Future work will explore adaptive credit-assignment "
        "hyper-heuristics under 5-fold cross-validation, payload-aware HTTP sub-classifiers, and cross-dataset validation."
    )

    # REFERENCES
    add_h1("REFERENCES")
    for ref in REFERENCES:
        add_p(ref, size=8.0, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=2.5)

    doc.save(str(DOCX_PATH))
    print("Saved Word document:", DOCX_PATH)


# ==============================================================================
# PART 2: BUILD IEEE TWO-COLUMN PDF (reportlab)
# ==============================================================================
def build_pdf():
    page_w, page_h = letter  # 612 x 792 pt (8.5 x 11 in)
    margin = 0.62 * inch
    gutter = 0.22 * inch
    usable_w = page_w - 2 * margin
    col_w = (usable_w - gutter) / 2.0
    usable_h = page_h - 2 * margin

    header_h = 1.50 * inch
    first_col_h = usable_h - header_h - 0.10 * inch

    # Frames for PageTemplates
    f_title = Frame(margin, page_h - margin - header_h, usable_w, header_h,
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="title")
    f_p1_l = Frame(margin, margin, col_w, first_col_h,
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p1l")
    f_p1_r = Frame(margin + col_w + gutter, margin, col_w, first_col_h,
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="p1r")

    f_l = Frame(margin, margin, col_w, usable_h,
                leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="l")
    f_r = Frame(margin + col_w + gutter, margin, col_w, usable_h,
                leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="r")

    f_wide = Frame(margin, margin, usable_w, usable_h,
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="wide")

    # Register full Unicode TrueType fonts for clean Greek/math/IEEE serif typography
    pdfmetrics.registerFont(TTFont("LiberationSerif", "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"))
    pdfmetrics.registerFont(TTFont("LiberationSerif-Bold", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"))
    pdfmetrics.registerFont(TTFont("LiberationSerif-Italic", "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"))
    pdfmetrics.registerFont(TTFont("LiberationSerif-BoldItalic", "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"))
    registerFontFamily(
        "LiberationSerif",
        normal="LiberationSerif",
        bold="LiberationSerif-Bold",
        italic="LiberationSerif-Italic",
        boldItalic="LiberationSerif-BoldItalic",
    )
    pdfmetrics.registerFont(TTFont("LiberationMono", "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"))
    pdfmetrics.registerFont(TTFont("LiberationMono-Bold", "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"))
    pdfmetrics.registerFont(TTFont("LiberationMono-Italic", "/usr/share/fonts/truetype/liberation/LiberationMono-Italic.ttf"))
    pdfmetrics.registerFont(TTFont("LiberationMono-BoldItalic", "/usr/share/fonts/truetype/liberation/LiberationMono-BoldItalic.ttf"))
    registerFontFamily(
        "LiberationMono",
        normal="LiberationMono",
        bold="LiberationMono-Bold",
        italic="LiberationMono-Italic",
        boldItalic="LiberationMono-BoldItalic",
    )
    pdfmetrics.registerFont(TTFont("DejaVuSerif", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))
    pdfmetrics.registerFont(TTFont("DejaVuSerif-Bold", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"))

    def on_page(canvas, doc):
        canvas.saveState()
        canvas.setFont("LiberationSerif", 8)
        canvas.setFillColor(colors.HexColor("#475569"))
        canvas.drawCentredString(page_w / 2.0, 0.36 * inch, f"Manuscript Prepared for Supervisor Review  |  Page {doc.page}")
        canvas.restoreState()

    doc = BaseDocTemplate(
        str(PDF_PATH),
        pagesize=letter,
        title=TITLE,
        author="[Authors Placeholder]",
    )
    doc.addPageTemplates([
        PageTemplate(id="FirstPage", frames=[f_title, f_p1_l, f_p1_r], onPage=on_page),
        PageTemplate(id="TwoCol", frames=[f_l, f_r], onPage=on_page),
        PageTemplate(id="Wide", frames=[f_wide], onPage=on_page),
    ])

    styles = getSampleStyleSheet()
    s_title = ParagraphStyle("Title", fontName="LiberationSerif-Bold", fontSize=18, leading=21, alignment=TA_CENTER, spaceAfter=6)
    s_auth = ParagraphStyle("Auth", fontName="LiberationSerif", fontSize=10.5, leading=13, alignment=TA_CENTER, spaceAfter=2)
    s_affil = ParagraphStyle("Affil", fontName="LiberationSerif-Italic", fontSize=9.0, leading=11.5, alignment=TA_CENTER, spaceAfter=2)
    s_email = ParagraphStyle("Email", fontName="LiberationSerif", fontSize=8.8, leading=11, alignment=TA_CENTER, spaceAfter=4)

    s_abs = ParagraphStyle("Abs", fontName="LiberationSerif-Bold", fontSize=8.7, leading=10.8, alignment=TA_JUSTIFY, spaceAfter=4)
    s_body = ParagraphStyle("Body", fontName="LiberationSerif", fontSize=9.4, leading=11.4, alignment=TA_JUSTIFY, spaceAfter=4)
    s_h1 = ParagraphStyle("H1", fontName="LiberationSerif-Bold", fontSize=10.2, leading=12.5, alignment=TA_CENTER,
                          spaceBefore=7, spaceAfter=3.5, textColor=colors.HexColor("#1B365D"))
    s_h2 = ParagraphStyle("H2", fontName="LiberationSerif-BoldItalic", fontSize=9.5, leading=11.5, alignment=TA_LEFT,
                          spaceBefore=5, spaceAfter=2)
    s_eq = ParagraphStyle("Eq", fontName="LiberationSerif-Italic", fontSize=8.8, leading=11, alignment=TA_CENTER,
                          spaceBefore=2.5, spaceAfter=3.5)
    s_cap = ParagraphStyle("Cap", fontName="LiberationSerif-Italic", fontSize=8.0, leading=9.8, alignment=TA_CENTER,
                           spaceBefore=2, spaceAfter=5)
    s_tcap = ParagraphStyle("TCap", fontName="LiberationSerif-Bold", fontSize=8.2, leading=10.0, alignment=TA_CENTER,
                            spaceBefore=5, spaceAfter=2.5, textColor=colors.HexColor("#1B365D"))
    s_ref = ParagraphStyle("Ref", fontName="LiberationSerif", fontSize=7.8, leading=9.6, alignment=TA_JUSTIFY, spaceAfter=2.2)
    s_alg = ParagraphStyle("Alg", fontName="LiberationMono", fontSize=6.8, leading=8.6, alignment=TA_LEFT)
    s_cell = ParagraphStyle("Cell", fontName="LiberationSerif", fontSize=7.1, leading=8.8, alignment=TA_LEFT)
    s_cell_c = ParagraphStyle("CellC", fontName="LiberationSerif", fontSize=7.1, leading=8.8, alignment=TA_CENTER)
    s_cell_b = ParagraphStyle("CellB", fontName="LiberationSerif-Bold", fontSize=7.1, leading=8.8, alignment=TA_CENTER, textColor=colors.white)
    s_cell_bl = ParagraphStyle("CellBL", fontName="LiberationSerif-Bold", fontSize=7.1, leading=8.8, alignment=TA_LEFT, textColor=colors.white)

    eq_paths = render_stix_equation_images()
    s_eqnum = ParagraphStyle("EqNum", fontName="LiberationSerif", fontSize=8.8, leading=11, alignment=TA_RIGHT)
    s_eqmeta = ParagraphStyle("EqMeta", fontName="LiberationSerif", fontSize=8.8, leading=11.5, alignment=TA_JUSTIFY, spaceAfter=2.4)

    def make_img(name: str, target_w: float):
        path = str(FIG_DIR / f"{name}.png")
        with PILImage.open(path) as im:
            iw, ih = im.size
        return RLImage(path, width=target_w, height=target_w * (ih / iw))

    def add_structured_eq_pdf(eq_num: int):
        spec = EQUATIONS[eq_num]
        eq_path = str(eq_paths[eq_num])
        with PILImage.open(eq_path) as im:
            iw, ih = im.size
        natural_w = (iw / 300.0) * inch
        natural_h = (ih / 300.0) * inch
        max_eq_w = col_w - 0.36 * inch
        if natural_w > max_eq_w:
            scale = max_eq_w / natural_w
            draw_w, draw_h = natural_w * scale, natural_h * scale
        else:
            draw_w, draw_h = natural_w, natural_h
        eq_img = RLImage(eq_path, width=draw_w, height=draw_h)
        eq_img.hAlign = "CENTER"
        tbl = RLTable(
            [[eq_img, Paragraph(f"({eq_num})", s_eqnum)]],
            colWidths=[col_w - 0.32 * inch, 0.32 * inch],
        )
        tbl.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (0, 0), "CENTER"),
            ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(KeepTogether([
            tbl,
            Paragraph(f"<b>Where:</b> {to_reportlab_html(spec['where'])}", s_eqmeta),
        ]))
        story.append(Paragraph(f"<b>Internal working:</b> {to_reportlab_html(spec['internal'])}", s_eqmeta))
        story.append(Paragraph(f"<b>Example:</b> {to_reportlab_html(spec['example'])}", s_eqmeta))
        story.append(Paragraph(f"<b>Purpose:</b> {to_reportlab_html(spec['purpose'])}",
                               ParagraphStyle("EqMetaEnd", parent=s_eqmeta, spaceAfter=4.5)))

    def make_table(data, col_widths, caption_text):
        rows = []
        for r_i, row in enumerate(data):
            r_cells = []
            is_hdr = (r_i == 0)
            is_tot = (r_i == len(data) - 1 and any(k in row[0] for k in ("Total", "Macro Average")))
            for c_i, val in enumerate(row):
                if is_hdr:
                    st = s_cell_bl if c_i == 0 else s_cell_b
                else:
                    st = ParagraphStyle("Tmp", parent=s_cell if c_i == 0 else s_cell_c,
                                        fontName="LiberationSerif-Bold" if is_tot else "LiberationSerif")
                r_cells.append(Paragraph(str(val), st))
            rows.append(r_cells)

        tbl = RLTable(rows, colWidths=col_widths, repeatRows=1)
        style_cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
            ("LINEABOVE", (0, 0), (-1, 0), 1.0, colors.HexColor("#1B365D")),
            ("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.HexColor("#1B365D")),
            ("LINEBELOW", (0, -1), (-1, -1), 1.0, colors.HexColor("#1B365D")),
            ("GRID", (0, 1), (-1, -1), 0.25, colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
            ("LEFTPADDING", (0, 0), (-1, -1), 3.0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3.0),
        ]
        for r_i in range(1, len(data)):
            if r_i == len(data) - 1 and any(k in data[r_i][0] for k in ("Total", "Macro Average")):
                style_cmds.append(("BACKGROUND", (0, r_i), (-1, r_i), colors.HexColor("#E2E8F0")))
            elif r_i % 2 == 0:
                style_cmds.append(("BACKGROUND", (0, r_i), (-1, r_i), colors.HexColor("#F8FAFC")))
        tbl.setStyle(TableStyle(style_cmds))
        return KeepTogether([Paragraph(caption_text, s_tcap), tbl, Spacer(1, 4)])

    story = []
    # Title block in Frame 1 (Title), then NextPageTemplate('TwoCol') after frame breaks
    story.append(Paragraph(TITLE, s_title))
    story.append(Paragraph(AUTHORS, s_auth))
    story.append(Paragraph(AFFILIATION, s_affil))
    story.append(Paragraph(EMAILS, s_email))
    story.append(Spacer(1, 2))
    # Frame break into left column of Page 1, and set template for page 2+ to TwoCol
    story.append(NextPageTemplate("TwoCol"))
    from reportlab.platypus import FrameBreak
    story.append(FrameBreak())

    story.append(Paragraph(f"<i>Abstract—</i>{ABSTRACT_TEXT}", s_abs))
    story.append(Paragraph(f"<i>Index Terms—</i>{KEYWORDS_TEXT}", s_abs))

    story.append(Paragraph("I. INTRODUCTION", s_h1))
    story.append(Paragraph(
        "The expansion of cloud-hosted web applications, APIs, and distributed enterprise services has widened the "
        "attack surface exposed to automated reconnaissance, application-layer exploits, credential stuffing, and "
        "denial-of-service campaigns [9], [10]. Traditional signature-based intrusion detection systems (IDS) match "
        "known byte sequences or static rule sets, leaving organizations vulnerable to zero-day variants, encrypted "
        "transport patterns, and polymorphic payloads. Supervised machine learning models operating on bidirectional "
        "network flow telemetry have therefore become central to modern Security Operations Center (SOC) architectures [1], [10].",
        s_body,
    ))
    story.append(Paragraph(
        "Among tabular classifiers, gradient boosted decision trees—and specifically eXtreme Gradient Boosting "
        "(XGBoost) [2]—deliver strong discriminative accuracy through histogram-based split acceleration, sparsity-aware "
        "branching, and explicit L1/L2 leaf-weight regularization [3], [11]. In real-world intrusion benchmarks such as "
        "CICIDS2017 [1], however, default configurations suffer from two coupled challenges: (1) extreme multiclass "
        "skew, where benign traffic and volumetric DoS floods outnumber rare exploits (Heartbleed, Web Attack – Sql "
        "Injection, Infiltration, Web Attack – XSS) by up to five orders of magnitude [6], [14]; and (2) coupled "
        "hyperparameter sensitivity across learning rate, tree depth, ensemble size, pruning penalties, and stochastic "
        "subsampling [13], [16].",
        s_body,
    ))
    story.append(Paragraph(
        "As a preliminary exploratory study prior to this work, we evaluated a binary (BENIGN vs. ATTACK) XGBoost and "
        "hyper-heuristic pipeline over a three-file CICIDS2017 subset (565,018 deduplicated flows), achieving 99.94% "
        "accuracy and 0.9987 binary F1. However, collapsing all attacks into a single malicious label conceals critical "
        "per-attack separation difficulties—especially among concurrent HTTP web attacks—that SOC analysts must resolve "
        "for actionable incident response.",
        s_body,
    ))
    story.append(Paragraph(
        "To overcome these limitations, this study designs and rigorously validates an end-to-end 15-class CICIDS2017 "
        "intrusion detection pipeline incorporating: (i) memory-bounded chunked streaming across all eight official "
        "captures (2,830,743 raw rows; 2,621,364 cleaned flows) within 4.0 GiB RAM; (ii) zero-leakage stratified "
        "60/20/20 partitioning with training-only variance filtering (78 to 68 active features); (iii) inverse-frequency "
        "balanced sample weighting without synthetic oversampling; (iv) a four-operator selection hyper-heuristic "
        "(H1–H4) optimizing Validation Macro F1 over 640,000 discrete configurations; and (v) transparent test-set "
        "auditing alongside live FastAPI/React deployment sustaining 47,408 flows/s throughput.",
        s_body,
    ))

    story.append(Paragraph("II. RELATED WORK", s_h1))
    story.append(Paragraph("A. Machine Learning and Gradient Boosting for NIDS", s_h2))
    story.append(Paragraph(
        "Surveys by Ahmad et al. [10] and Kilincer et al. [9] establish that tree-based ensembles consistently rival "
        "or outperform deep neural models on tabular flow benchmarks while offering substantially lower compute overhead "
        "and interpretable gain rankings. Building on Friedman's gradient boosting formulation [3], Chen and Guestrin's "
        "XGBoost [2] introduced second-order Taylor approximations and regularized leaf penalties, and Dhaliwal et al. "
        "[11] demonstrated its effectiveness for network intrusion classification.",
        s_body,
    ))
    story.append(Paragraph("B. CICIDS2017 Dataset Characterization and Imbalance", s_h2))
    story.append(Paragraph(
        "Sharafaldin et al. [1] generated CICIDS2017 across five days covering 14 attack categories. Panigrahi and "
        "Borah [6] documented extreme class imbalance, infinite/NaN artifacts, and duplicate rows, while Engelen "
        "et al. [7] and Rosay et al. [8] analyzed flow-extraction and labeling subtleties in CICFlowMeter captures. "
        "He and Garcia [14] contrasted algorithmic cost-sensitive weighting against synthetic oversampling like SMOTE "
        "[15], noting that weighting preserves authentic empirical flow distributions.",
        s_body,
    ))
    story.append(Paragraph("C. Hyperparameter Optimization and Hyper-Heuristics", s_h2))
    story.append(Paragraph(
        "Random search improves over exhaustive grid search in high-dimensional parameter spaces [16]. Swarm "
        "metaheuristics such as improved Whale Optimization [12] and hyperparameter-tuned XGBoost on CSE-CIC-IDS 2018 "
        "[13] improved IDS accuracy. Complementarily, Burke et al. [4] and Drake et al. [5] formalized selection "
        "hyper-heuristics that coordinate modular low-level perturbation operators over structured subspaces.",
        s_body,
    ))

    story.append(Paragraph("III. PROBLEM STATEMENT AND RESEARCH GAP", s_h1))
    story.append(Paragraph(
        "Let D = {(x_i^raw, y_i)}_{i=1}^N denote a network flow dataset where x_i^raw in R^78 maps to y_i in {0,...,14} across "
        "K=15 CICIDS2017 classes. In the cleaned 8-file corpus (2,621,364 flows), the majority-to-minority ratio reaches "
        "2,178,503 : 11 (approx. 198,046 : 1 between BENIGN and Heartbleed). Existing IDS studies frequently exhibit "
        "three methodological gaps: (1) subset bias or binary label collapsing that hides multi-class HTTP attack "
        "confusion; (2) preprocessing leakage from fitting selectors prior to train/test splitting; and (3) unreported "
        "validation-to-test generalization gaps when coupled boosting parameters over-specialize on minority boundaries.",
        s_body,
    ))

    # Wide showcase block 1: Table I + Fig 1, then Table II + Table III on next page
    story.append(NextPageTemplate("Wide"))
    story.append(PageBreak())
    story.append(make_table(TABLE_1, [1.20 * inch, 1.05 * inch, 1.25 * inch, 1.55 * inch, usable_w - 5.05 * inch],
                            "TABLE I: Comparison of Representative Prior Work and the Proposed 15-Class Framework"))
    story.append(Spacer(1, 8))
    story.append(KeepTogether([make_img("fig1_system_architecture", usable_w),
                               Paragraph("Fig. 1. End-to-end 15-class XGBoost network intrusion detection and selection hyper-heuristic pipeline.", s_cap)]))
    story.append(PageBreak())
    story.append(make_table(TABLE_2, [2.85 * inch, 0.72 * inch, 0.78 * inch, usable_w - 4.35 * inch],
                            "TABLE II: Per-File Raw and Cleaned Record Breakdown Across All Eight Official CICIDS2017 Captures"))
    story.append(Spacer(1, 8))
    story.append(make_table(TABLE_3, [2.05 * inch, 0.85 * inch, 0.85 * inch, 0.85 * inch, 0.88 * inch, 0.88 * inch, usable_w - 6.36 * inch],
                            "TABLE III: Complete 15-Class Distribution Across Raw, Cleaned, Working, and Stratified 60/20/20 Splits"))

    # Return to TwoCol
    story.append(NextPageTemplate("TwoCol"))
    story.append(PageBreak())

    story.append(Paragraph("IV. PROPOSED METHODOLOGY", s_h1))
    story.append(Paragraph("A. Streaming Cleaning and Stratified Sampling", s_h2))
    story.append(Paragraph(
        "Each of the eight CICIDS2017 CSV captures is downloaded sequentially and streamed in 120,000-row chunks inside "
        "4.0 GiB RAM. Column headers are trimmed, Latin-1 dash encodings normalized, features cast to float32, +/-Inf "
        "replaced with NaN and dropped, and intra-chunk duplicates removed before purging temporary disk caches. To preserve "
        "100% of all 11 minority and medium classes while bounding peak RAM, massive classes are stratified-capped "
        "(BENIGN: 48,000 [6,000/file]; DoS Hulk, PortScan, DDoS: 20,000 each), leaving 142,086 unique flows after "
        "cross-chunk deduplication.",
        s_body,
    ))
    story.append(Paragraph("B. Multiclass Intrusion Detection Formulation and Variance Selection", s_h2))
    story.append(Paragraph(
        "Stratified partitioning (seed=42) yields 60% training (85,251), 20% validation (28,417), and 20% untouched "
        "test (28,418) splits. Feature selection and target encoding are fit strictly on training data:",
        s_body,
    ))
    add_structured_eq_pdf(1)

    story.append(Paragraph("C. Cost-Sensitive Class Imbalance Weighting", s_h2))
    story.append(Paragraph(
        "Rather than generating synthetic samples via SMOTE [15], authentic packet-flow distributions are preserved "
        "using inverse-frequency sample weights computed on each fitted training partition:",
        s_body,
    ))
    add_structured_eq_pdf(2)

    story.append(Paragraph("D. XGBoost Internal Multiclass Prediction Mechanism", s_h2))
    story.append(Paragraph(
        "Both Baseline and Optimized models instantiate XGBClassifier with objective='multi:softprob', num_class=15, "
        "and tree_method='hist' [2], maintaining K=15 parallel sequences of T regression trees (15T total trees):",
        s_body,
    ))
    add_structured_eq_pdf(3)
    story.append(Paragraph("The 15 raw class margins are converted into multiclass probabilities via softmax:", s_body))
    add_structured_eq_pdf(4)
    story.append(Paragraph("Final discrete class prediction selects the index with highest probability:", s_body))
    add_structured_eq_pdf(5)

    story.append(Paragraph("E. Multiclass Training Objective vs. Evaluation Loss", s_h2))
    story.append(Paragraph(
        "Our implementation distinguishes the weighted regularized training objective from unweighted test evaluation loss. "
        "During training, XGBoost minimizes sample-weighted cross-entropy plus tree complexity penalties:",
        s_body,
    ))
    add_structured_eq_pdf(6)
    story.append(Paragraph("On the untouched test set, model_evaluation.py evaluates unweighted clipped multiclass log loss:", s_body))
    add_structured_eq_pdf(7)

    story.append(Paragraph("F. Selection Hyper-Heuristic Optimization Framework (H1–H4)", s_h2))
    story.append(Paragraph(
        "To tune XGBoost without touching D_test, hyper_heuristic.py defines a nine-dimensional discrete grid Theta:",
        s_body,
    ))
    add_structured_eq_pdf(8)
    story.append(Paragraph("Four modular low-level operators H = {H1, H2, H3, H4} perturb designated parameter subsets of incumbent theta*:", s_body))
    add_structured_eq_pdf(9)
    story.append(Paragraph("Over M = 12 iterations, the high-level controller runs round-robin coverage then uniform operator sampling with greedy elitist acceptance:", s_body))
    add_structured_eq_pdf(10)

    alg_rows = [[Paragraph("<br/>".join(ALGORITHM_LINES), s_alg)]]
    alg_tbl = RLTable(alg_rows, colWidths=[col_w])
    alg_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("LINEABOVE", (0, 0), (-1, 0), 1.0, colors.HexColor("#1B365D")),
        ("LINEBELOW", (0, 0), (-1, -1), 1.0, colors.HexColor("#1B365D")),
        ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#94A3B8")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(KeepTogether([alg_tbl, Spacer(1, 5)]))
    story.append(Paragraph(
        "Once theta* is returned, the final Optimized model trains from scratch on full D_train (85,251 rows) using "
        "balanced weights and is evaluated once alongside Baseline XGBoost on D_test.",
        s_body,
    ))

    story.append(Paragraph("G. Optimization Fitness Function: Validation Macro F1", s_h2))
    story.append(Paragraph("Each candidate theta^(m) is evaluated exclusively on D_val (28,417 rows) using unweighted Macro F1:", s_body))
    add_structured_eq_pdf(11)

    story.append(Paragraph("H. Final Multiclass Prediction Pipeline in Production", s_h2))
    story.append(Paragraph(
        "Fitted VarianceThreshold selector, LabelEncoder, serialized models, and training statistics (feature_schema.json) "
        "are served by a Python FastAPI service fronted by an Express/React SOC dashboard:",
        s_body,
    ))
    add_structured_eq_pdf(12)

    story.append(Paragraph("V. DATASET DESCRIPTION", s_h1))
    story.append(Paragraph(
        "Tables II and III summarize the complete 8-file CICIDS2017 ingestion (2,830,743 raw -> 2,621,364 cleaned -> "
        "142,086 working rows across 15 classes; Fig. 2). Train-only VarianceThreshold pruned 10 zero-variance columns "
        "(Bwd PSH Flags, Fwd/Bwd URG Flags, CWE Flag Count, and six Fwd/Bwd Avg Bulk columns), retaining 68 features.",
        s_body,
    ))
    story.append(KeepTogether([make_img("fig2_dataset_distribution", col_w),
                               Paragraph("Fig. 2. Log-scale comparison of cleaned corpus vs. stratified working corpus.", s_cap)]))

    story.append(Paragraph("VI. EXPERIMENTAL SETUP AND OPTIMIZATION", s_h1))
    story.append(Paragraph(
        "Experiments executed in the recorded workspace: Linux (x86_64), 2 vCPU cores, 4.0 GiB RAM (0 B swap), "
        "XGBoost 2.1.4, scikit-learn 1.6.1, pandas 2.2.3, NumPy 2.1.3 under Python 3.11.2 (Python 3.12 runtime-compatible), "
        "seed=42. Table IV specifies the baseline and optimal configuration theta*.",
        s_body,
    ))
    story.append(make_table(TABLE_4, [1.05 * inch, 0.52 * inch, 1.35 * inch, col_w - 2.92 * inch],
                            "TABLE IV: Baseline Parameters, 9-D Grid, and Optimal theta*"))
    story.append(Paragraph(
        "Across 12 iterations totaling 74.24 s (mean 6.19 s/iter), Iteration 5 (H2) raised Validation Macro F1 from "
        "0.885834 to 0.895212, and Iteration 10 (H1) reached the peak 0.905378 (+0.019544) with eta=0.20, alpha=0.10, "
        "and lambda=2.00 (Fig. 3). H2 yielded the highest mean score (0.8748), while H1 produced the peak incumbent.",
        s_body,
    ))
    story.append(KeepTogether([make_img("fig3_optimization_trajectory", col_w),
                               Paragraph("Fig. 3. Hyper-heuristic search trajectory (a) and operator summary (b).", s_cap)]))

    story.append(Paragraph("VII. EXPERIMENTAL RESULTS AND EVALUATION", s_h1))
    story.append(Paragraph("A. Evaluation Metrics", s_h2))
    story.append(Paragraph(
        "On the untouched test set (N_te = 28,418), models are evaluated via Accuracy, Precision, Recall, F1_c and Macro F1 "
        "from Eq. (11), Support-Weighted F1, and clipped Multiclass Log Loss from Eq. (7):",
        s_body,
    ))
    add_structured_eq_pdf(13)
    story.append(Paragraph(
        "Optimized XGBoost improved Test Accuracy from 99.1590% to 99.1942% (+0.0352%, cutting total errors from 239 "
        "to 229) and Weighted F1 from 0.991793 to 0.991961, while Baseline retained slightly higher Macro F1 "
        "(0.931341 vs. 0.927987, delta -0.003354) and lower Log Loss (0.025094 vs. 0.028308; Table VI, Fig. 4).",
        s_body,
    ))
    story.append(make_table(TABLE_6, [1.40 * inch, 0.68 * inch, 0.68 * inch, col_w - 2.76 * inch],
                            "TABLE VI: Baseline vs. Optimized Test Metrics (N_te = 28,418)"))
    story.append(KeepTogether([make_img("fig4_overall_comparison", col_w),
                               Paragraph("Fig. 4. Overall test classification metrics (a) and runtime/calibration cost (b).", s_cap)]))
    story.append(KeepTogether([make_img("fig5_per_class_f1", col_w),
                               Paragraph("Fig. 5. Per-class test F1 comparison across all 15 CICIDS2017 categories.", s_cap)]))
    story.append(KeepTogether([make_img("fig7_feature_importance", col_w),
                               Paragraph("Fig. 7. Top-15 split-gain features in Optimized XGBoost.", s_cap)]))

    # Wide showcase page for Table V, Table VII, Fig 6
    story.append(NextPageTemplate("Wide"))
    story.append(PageBreak())
    story.append(make_table(TABLE_5, [0.40 * inch, 0.40 * inch, 1.38 * inch, 2.15 * inch, 0.80 * inch, 0.80 * inch, 0.62 * inch, usable_w - 6.55 * inch],
                            "TABLE V: Complete 12-Iteration Selection Hyper-Heuristic Log (Initial Val Macro F1 = 0.885834)"))
    story.append(make_table(TABLE_7, [1.82 * inch, 0.58 * inch, 0.65 * inch, 0.65 * inch, 0.65 * inch, 0.65 * inch, 0.65 * inch, 0.65 * inch, usable_w - 6.30 * inch],
                            "TABLE VII: Per-Class Untouched Test Performance Across All 15 CICIDS2017 Categories"))
    story.append(KeepTogether([make_img("fig6_confusion_matrix_comparison", usable_w * 0.82),
                               Paragraph("Fig. 6. Row-normalized 15x15 confusion matrix for Optimized XGBoost (a) and Web Attack sub-matrix vs. Baseline (b).", s_cap)]))

    story.append(NextPageTemplate("TwoCol"))
    story.append(PageBreak())

    story.append(Paragraph("VIII. DISCUSSION", s_h1))
    story.append(Paragraph(
        "Three technical factors explain why a +0.0195 Validation Macro F1 gain yielded a -0.0034 Test Macro F1 shift: "
        "(1) Search-to-full capacity mismatch: theta* was discovered on D_search (20,415 rows) and re-trained on "
        "85,251 rows with aggressive step size (eta=0.20) and depth (D_max=7), sharpening boundaries for higher-support "
        "classes; (2) Equal 1/15 macro-averaging sensitivity: the -0.0846 XSS drop weighed 6.67% of Macro F1, exceeding "
        "gains on Brute Force (+0.0254), Bot (+0.0059), and DoS Slowhttptest (+0.0029); and (3) HTTP flow-telemetry "
        "overlap: Brute Force (n=294) and XSS (n=130) share port-80 Thursday traffic profiles without packet payloads [7], "
        "causing 149 mutual cross-confusions while keeping benign false alarms near zero (1 XSS flow predicted as BENIGN).",
        s_body,
    ))
    story.append(Paragraph(
        "On ultra-rare classes (Heartbleed n=2, Sql Injection n=4, Infiltration n=7), single-sample shifts cause wide "
        "precision variance. Crucially, to preserve strict test integrity, no further optimization was performed after "
        "examining X_test; subsequent tuning with larger budgets, 5-fold CV, or early stopping must rely exclusively "
        "on D_val or fresh external corpora such as LYCOS-IDS2017 [8] and CSE-CIC-IDS2018 [13].",
        s_body,
    ))

    story.append(Paragraph("IX. CONCLUSION AND FUTURE SCOPE", s_h1))
    story.append(Paragraph(
        "This paper presented a 15-class CICIDS2017 XGBoost intrusion detection system combining 4 GiB streaming "
        "cleaning, zero-leakage train-only variance selection (78 to 68 features), inverse-frequency sample weighting, "
        "and H1–H4 selection hyper-heuristics. Optimization raised Validation Macro F1 to 0.9054 and achieved 99.19% "
        "test accuracy, 0.9920 weighted F1, >=0.99 F1 on 10 classes, and 47,408 flows/s inference speed while transparently "
        "documenting the Brute Force/XSS boundary trade-off. Future work will explore adaptive credit-assignment "
        "hyper-heuristics under 5-fold cross-validation, payload-aware HTTP sub-classifiers, and cross-dataset validation.",
        s_body,
    ))

    story.append(Paragraph("REFERENCES", s_h1))
    for ref in REFERENCES:
        story.append(Paragraph(ref, s_ref))

    doc.build(story)
    print("Saved IEEE PDF:", PDF_PATH)


if __name__ == "__main__":
    build_docx()
    build_pdf()
