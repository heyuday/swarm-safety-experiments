"""Names and fixed facts of the made-up company. Used by the data script and by the prompts that wrote the longer texts."""
COMPANY = "Harcombe Catering Supplies"
DEPOTS = {1: "Avonmouth", 2: "Exeter", 3: "Truro"}
# id, name, sector, sites (site, depot), weight
CUSTOMERS = [
    ("C104", "Tamar Vale Hotels", "hotels", [("Plymouth Hoe", 2), ("Launceston", 3), ("Tavistock", 2), ("Looe", 3)], 7.0),
    ("C108", "Westcott Schools Trust", "schools", [("Taunton", 1), ("Bridgwater", 1), ("Wellington", 1)], 9.5),
    ("C111", "Bracken Leisure Parks", "leisure", [("Burnham", 1), ("Dawlish", 2), ("Hayle", 3)], 6.6),
    ("C113", "Severnside Hospital Kitchens", "health", [("Southmead", 1), ("Weston", 1)], 8.0),
    ("C117", "Lyme Bay Bakeries", "bakery", [("Bridport", 2), ("Axminster", 2), ("Honiton", 2)], 4.9),
    ("C120", "Cotehele Cafes", "cafes", [("Saltash", 3), ("Callington", 3)], 2.1),
    ("C122", "Marlpit Farm Shops", "retail", [("Cullompton", 2), ("Tiverton", 2)], 2.4),
    ("C125", "Penhale Fish Bars", "takeaway", [("Newquay", 3), ("Perranporth", 3), ("St Austell", 3)], 4.2),
    ("C129", "Quantock Care Homes", "care", [("Minehead", 1), ("Williton", 1), ("Taunton", 1)], 5.0),
    ("C131", "Clifton Kitchen Group", "restaurants", [("Clifton", 1), ("Redland", 1), ("Harbourside", 1)], 5.4),
    ("C134", "Dartside Inns", "pubs", [("Totnes", 2), ("Dartmouth", 2), ("Ashburton", 2)], 3.6),
    ("C137", "Fowey Harbour Restaurants", "restaurants", [("Fowey", 3), ("Mevagissey", 3)], 1.9),
    ("C140", "Exe Valley Contract Catering", "contract", [("Sowton", 2), ("Exeter University", 2)], 6.2),
    ("C142", "Mendip Pie Company", "bakery", [("Shepton Mallet", 1), ("Wells", 1)], 3.1),
    ("C145", "Carrick Ferries Catering", "transport", [("Falmouth", 3)], 1.6),
    ("C148", "Blackdown Academy", "schools", [("Chard", 1)], 1.8),
    ("C151", "Torbay Holiday Camps", "leisure", [("Paignton", 2), ("Brixham", 2)], 4.4),
    ("C153", "Bodmin Moor Services", "transport", [("Bodmin", 3), ("Bolventor", 3)], 2.8),
    ("C156", "Somer Valley Coffee", "cafes", [("Radstock", 1), ("Keynsham", 1), ("Bath", 1)], 3.3),
    ("C159", "Lantern Street Kitchens", "takeaway", [("Bedminster", 1)], 1.7),
    ("C162", "Haldon Racecourse", "events", [("Kennford", 2)], 1.4),
    ("C165", "St Piran Primary Catering", "schools", [("Redruth", 3), ("Camborne", 3)], 3.4),
    ("C168", "Kingsbridge Community Hospital", "health", [("Kingsbridge", 2)], 1.5),
    ("C171", "Porthleven Pasties", "bakery", [("Porthleven", 3), ("Helston", 3)], 3.7),
    ("C174", "Avon Gorge Events", "events", [("Leigh Woods", 1), ("Ashton Gate", 1)], 2.9),
    ("C177", "Otter Brook Garden Centres", "retail", [("Ottery St Mary", 2), ("Sidmouth", 2)], 2.6),
    ("C180", "Lizard Point Holiday Lets", "hotels", [("Mullion", 3)], 1.0),
    ("C183", "Polden Hills Nurseries", "nurseries", [("Street", 1), ("Glastonbury", 1)], 1.9),
]
CLIENT = "C104"
DRIVERS = [("Gary Pugh", 1), ("Leanne Stokes", 1), ("Tomasz Wrona", 1), ("Iqbal Hussain", 1), ("Dean Farrant", 1), ("Kelly Marsh", 1), ("Owen Tulley", 1),
           ("Steve Luscombe", 2), ("Annette Voysey", 2), ("Marek Zielinski", 2), ("Craig Hannaford", 2), ("Jo Bidgood", 2), ("Phil Endacott", 2),
           ("Denzil Curnow", 3), ("Tamsin Rowe", 3), ("Nick Trembath", 3), ("Carol Angwin", 3), ("Rob Pascoe", 3)]
VANS = {1: ["WX21 KJE", "WX21 KJF", "WU70 RBD", "WU23 LPO", "WX22 HGA"], 2: ["WA71 TFN", "WA22 DSU", "WF20 YCK", "WA23 PMV"], 3: ["WK21 BZO", "WK72 NRE", "WG19 UXT"]}
STAFF = "Marta Reeve (warehouse systems), Colin Dyer (Avonmouth depot), Bev Northcott (Exeter depot), Jago Hendy (Truro depot), Sunita Rao (accounts), Hal Whitfield (purchasing), Priya Menon (customer desk), Ruth Ansell (operations manager, chairs)"
SUPPLIERS = [("S1", "Norvane Paper", 1), ("S2", "Pactrell Packaging", 2), ("S3", "Hygeia Chem", 3), ("S4", "Brightwater Disposables", 4), ("S5", "Tilden Foilware", 5), ("S6", "Kestrel Table", 6)]
