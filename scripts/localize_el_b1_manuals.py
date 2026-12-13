"""Localise the generated Greek B1 general manuals.

`extract_manuals.py` writes an English frame around every curriculum. The A1 and A2 Greek manuals were
localised after generation; B1 is localised here so the new track matches them.

    python3 scripts/localize_el_b1_manuals.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / 'manuals/el/general/b1'

REPLACEMENTS = [
    ('EL Grammar Manual — General (B1)', 'Εγχειρίδιο γραμματικής EL — Γενικό (B1)'),
    ('EL Vocabulary Manual — General (B1)', 'Εγχειρίδιο λεξιλογίου EL — Γενικό (B1)'),
    ('EL Communication Manual — General (B1)', 'Εγχειρίδιο επικοινωνίας EL — Γενικό (B1)'),
    ('EL General Manual (B1) · Student Portal', 'Εγχειρίδιο EL — Γενικό (B1) · Πύλη μαθητή'),
    ('EL General Course (B1)', 'Μαθήματα EL — Γενικά (B1)'),
    ('Student Course Manuals · EL', 'Εγχειρίδια μαθητή · EL'),
    ('Welcome to your course manual directory. Below you can access your core study manuals, topic lesson pages, and print editions for this level.',
     'Καλώς ήρθατε στον κατάλογο εγχειριδίων του μαθήματος. Παρακάτω βρίσκετε τα βασικά εγχειρίδια, τις σελίδες μαθημάτων ανά θέμα και τις έντυπες εκδόσεις για αυτό το επίπεδο.'),
    ('Keep this link saved for your live lessons and homework. Your teacher will assign specific sections from these manuals.',
     'Κρατήστε αυτόν τον σύνδεσμο για τα ζωντανά μαθήματα και την εργασία σας. Ο δάσκαλός σας θα σας αναθέτει συγκεκριμένες ενότητες από αυτά τα εγχειρίδια.'),
    ('🎯 Student Direct Access:', '🎯 Άμεση πρόσβαση μαθητή:'),
    ('📚 Full Interactive Level Textbooks & Lesson Pages:', '📚 Πλήρη διαδραστικά εγχειρίδια επιπέδου και σελίδες μαθημάτων:'),
    ('Access the complete, topic-by-topic interactive textbooks for EL B1:', 'Ανοίξτε τα πλήρη διαδραστικά εγχειρίδια ανά θέμα για EL B1:'),
    ('📘 Open Full Grammar Textbook Hub →', '📘 Άνοιγμα πλήρους εγχειριδίου γραμματικής →'),
    ('📚 Open Full Vocabulary Textbook Hub →', '📚 Άνοιγμα πλήρους εγχειριδίου λεξιλογίου →'),
    ('💬 Open Communication Hub →', '💬 Άνοιγμα κέντρου επικοινωνίας →'),
    ('🖨️ Printable A4 Booklet Edition →', '🖨️ Έντυπη έκδοση A4 →'),
    ('Open Grammar Manual →', 'Άνοιγμα εγχειριδίου γραμματικής →'),
    ('Open Vocabulary Manual →', 'Άνοιγμα εγχειριδίου λεξιλογίου →'),
    ('Open Communication Manual →', 'Άνοιγμα εγχειριδίου επικοινωνίας →'),
    ('Grammar rules, sentence formulas, and structural explanations.', 'Κανόνες γραμματικής, δομικοί τύποι και δομικές εξηγήσεις.'),
    ('Thematic word lists, key phrases, and target expressions.', 'Θεματικές λίστες λέξεων, βασικές φράσεις και εκφράσεις-στόχοι.'),
    ('Dialogues, speaking tasks, and interactive prompts.', 'Διάλογοι, εργασίες ομιλίας και διαδραστικά ερωτήματα.'),
    ('Complete interactive grammar rules, structural formulas, and teaching notes.', 'Πλήρεις διαδραστικοί κανόνες γραμματικής, δομικοί τύποι και διδακτικές σημειώσεις.'),
    ('Structured thematic word lists, target expressions, and key phrases.', 'Δομημένες θεματικές λίστες λέξεων, εκφράσεις-στόχοι και βασικές φράσεις.'),
    ('Interactive dialogues, production tasks, and pedagogical adaptations.', 'Διαδραστικοί διάλογοι, εργασίες παραγωγής και παιδαγωγικές προσαρμογές.'),
    ('Grammar Focus Points:', 'Βασικά σημεία γραμματικής:'),
    ('I can:', 'Μπορώ να:'),
    ('Lesson Code:', 'Κωδικός μαθήματος:'),
    ('Goal (Can-Do):', 'Στόχος (Μπορώ να):'),
    ('Pronunciation Focus:', 'Εστίαση στην προφορά:'),
    ('Examples:', 'Παραδείγματα:'),
    ('Notes:', 'Σημειώσεις:'),
    ('Note:', 'Σημείωση:'),
    ('📄 Download Markdown Version', '📄 Λήψη έκδοσης Markdown'),
    ('← Back to Student Course Hub', '← Πίσω στο κέντρο μαθημάτων'),
    ('© COSYmanuals. Derived Interactive Grammar Textbook.', '© COSYmanuals. Παράγωγο διαδραστικό εγχειρίδιο γραμματικής.'),
    ('© COSYmanuals. Derived Interactive Vocabulary Manual.', '© COSYmanuals. Παράγωγο διαδραστικό εγχειρίδιο λεξιλογίου.'),
    ('© COSYmanuals. Derived Interactive Communication Manual.', '© COSYmanuals. Παράγωγο διαδραστικό εγχειρίδιο επικοινωνίας.'),
    ('📖 COSYmanuals · Grammar Reference', '📖 COSYmanuals · Οδηγός γραμματικής'),
    ('🗂️ COSYmanuals · Vocabulary Manual', '🗂️ COSYmanuals · Εγχειρίδιο λεξιλογίου'),
    ('💬 COSYmanuals · Communication & Practice', '💬 COSYmanuals · Επικοινωνία και εξάσκηση'),
    ('📚 Open Full Level Textbook & Topic Lessons →', '📚 Άνοιγμα πλήρους εγχειριδίου επιπέδου και μαθημάτων ανά θέμα →'),
    ('📚 Open Full Level Vocabulary Textbook & Topic Lessons →', '📚 Άνοιγμα πλήρους εγχειριδίου λεξιλογίου και μαθημάτων ανά θέμα →'),
    ('📚 Open Full Level Communication Textbook & Topic Lessons →', '📚 Άνοιγμα πλήρους εγχειριδίου επικοινωνίας και μαθημάτων ανά θέμα →'),
    ('Derived Manual Document', 'Παράγωγο έγγραφο εγχειριδίου'),
    ('Extracted automatically from COSYplatform curriculum source dataset. Do not hand-edit directly.',
     'Εξάγεται αυτόματα από το σύνολο δεδομένων του προγράμματος σπουδών του COSYplatform. Μην το επεξεργάζεστε χειροκίνητα.'),
    ('Grammar Manual', 'Εγχειρίδιο γραμματικής'),
    ('Vocabulary Manual', 'Εγχειρίδιο λεξιλογίου'),
    ('Communication Manual', 'Εγχειρίδιο επικοινωνίας'),
    ('<html lang="en" data-lang-theme="el">', '<html lang="el" data-lang-theme="el">'),
    ('General', 'Γενικό'),
    ('&copy; COSYmanuals. Derived Interactive Grammar Textbook.', '&copy; COSYmanuals. Παράγωγο διαδραστικό εγχειρίδιο γραμματικής.'),
    ('💬 Communication', '💬 Επικοινωνία'),
    ('📖 Grammar', '📖 Γραμματική'),
    ('🗂️ Vocabulary', '🗂️ Λεξιλόγιο'),
    ('📖 Derived Course Manuals (B1):', '📖 Παράγωγα εγχειρίδια μαθήματος (B1):'),
    ('&copy; COSYmanuals. Direct Student Course Resource.', '&copy; COSYmanuals. Άμεσος πόρος μαθημάτων για μαθητές.'),
    ('&larr; Back to Student Course Hub', '&larr; Πίσω στο κέντρο μαθημάτων'),
    ('© COSYmanuals. Direct Student Course Resource.', '© COSYmanuals. Άμεσος πόρος μαθημάτων για μαθητές.'),
    ('**Teaching Notes & Rules:**', '**Διδακτικές σημειώσεις και κανόνες:**'),
    ('**Target Vocabulary:**', '**Λεξιλόγιο-στόχος:**'),
]

for path in sorted(TARGET.glob('*')):
    if path.suffix not in ('.html', '.md'):
        continue
    text = path.read_text(encoding='utf-8')
    for old, new in REPLACEMENTS:
        text = text.replace(old, new)
    text = re.sub(r'Unit (\d+): Ενότητα \1:', r'Ενότητα \1:', text)
    text = re.sub(r'Unit (\d+):', r'Ενότητα \1:', text)
    text = re.sub(r'Lesson (\d+):', r'Μάθημα \1:', text)
    path.write_text(text, encoding='utf-8')
    print('localised', path.relative_to(ROOT))
