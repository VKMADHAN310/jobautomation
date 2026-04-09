"""
config.py — Central configuration for all job portal API integrations.

PORTALS is a flat list. Each entry has a "platform" field that tells main.py
which fetcher class to use. To add a new company:

  • Same platform (e.g. another Lever company):
      Just add a new dict with "platform": "lever" and the company-specific fields.

  • New platform (e.g. Ashby, Workday, Greenhouse):
      1. Create portals/<platform>.py implementing BasePortalFetcher.
      2. Register the fetcher class in main.py's PLATFORM_FETCHER_MAP.
      3. Add config entries here.

Fields per portal:
  name               : Human-readable company name (used in reports)
  platform           : Fetcher key — maps to PLATFORM_FETCHER_MAP in main.py
  api_url            : Endpoint URL (GET or POST depending on platform)
  payload            : Request body for POST-based APIs (ignored by GET-based scrapers)
  job_link_template  : Python .format() template; use {job_id} as placeholder.
                       Set to None if links are built by the fetcher itself.
  headers            : Optional dict of extra HTTP headers
  company_slug       : (Lever / Ashby) — the URL slug identifying the company
"""

PORTALS = [
    # ══════════════════════════════════════════════════════════════════════════════
    #  CUSTOM API  — companies with their own proprietary recruitment API
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Anuttacon",
        "platform": "anuttacon",
        "api_url": "https://api-web.anuttacon.com/recruitment/user/job_list",
        "payload": {
            "job_name": "",
            "department_ids": [],
            "location_ids": [],
            "employment_types": [],
            "page_size": 50,
            "page": 1,
        },
        "job_link_template": "https://www.anuttacon.com/recruitment/job/{job_id}",
    },

    # ══════════════════════════════════════════════════════════════════════════════
    #  LEVER  — https://jobs.lever.co/<company_slug>
    #  To add another Lever company: copy a block, change name & company_slug.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Boson AI",
        "platform": "lever",
        "company_slug": "bosonai",
    },
    {
        "name": "Jitx",
        "platform": "lever",
        "company_slug": "jitxinc",
    },
    {
        "name": "LlamaIndex",
        "platform": "ashby",
        "company_slug": "llamaindex",
    },
    {
        "name": "Simulmedia",
        "platform": "lever",
        "company_slug": "simulmedia",
    },
    {
        "name": "Electronic Arts",
        "platform": "ea",
        "api_url": "https://jobs.ea.com/en_US/careers/SearchJobs/?8171=%5B10618%5D&8171_format=5683&listFilterMode=1&jobRecordsPerPage=20&",
    },
    {
        "name": "Roblox",
        "platform": "lever",
        "company_slug": "zoox",
    },
    {
        "name": "Zoox",
        "platform": "lever",
        "company_slug": "zoox",
    },
    {
        "name": "Lendbuzz",
        "platform": "lever",
        "company_slug": "lendbuzz",
    },
    {
        "name": "Solar Landscape",
        "platform": "lever",
        "company_slug": "solarlandscape",
    },
    {
        "name": "Plaid",
        "platform": "lever",
        "company_slug": "plaid",
    },
    {
        "name": "Espresso",
        "platform": "lever",
        "company_slug": "Espresso",
    },
    {
        "name": "Mistral",
        "platform": "lever",
        "company_slug": "mistral",
    },
    {
        "name": "Subsense",
        "platform": "lever",
        "company_slug": "subsense",
    },
    {
        "name": "Eliyan",
        "platform": "lever",
        "company_slug": "eliyan",
    },
    {
        "name": "Simbe Robotics",
        "platform": "lever",
        "company_slug": "SimbeRobotics",
    },
    {
        "name": "Vail Systems",
        "platform": "lever",
        "company_slug": "vailsys",
    },
    {
        "name": "Waabi",
        "platform": "lever",
        "company_slug": "waabi",
    },
    {
        "name": "AI Fund",
        "platform": "lever",
        "company_slug": "AIFund",
    },
    {
        "name": "Arbitrum Foundation",
        "platform": "lever",
        "company_slug": "arbitrumfoundation",
    },
    {
        "name": "Cyngn",
        "platform": "lever",
        "company_slug": "cyngn",
    },
    {
        "name": "Finix",
        "platform": "lever",
        "company_slug": "finix",
    },
    {
        "name": "GenBio",
        "platform": "lever",
        "company_slug": "genbio",
    },
    {
        "name": "Field AI",
        "platform": "lever",
        "company_slug": "field-ai",
    },
    {
        "name": "MCA Connect",
        "platform": "lever",
        "company_slug": "mcaconnect",
    },
    {
        "name": "Molten Industries",
        "platform": "lever",
        "company_slug": "moltenindustries",
    },
    {
        "name": "Onehouse",
        "platform": "lever",
        "company_slug": "Onehouse",
    },

    # {
    #     "name": "Another Lever Company",
    #     "platform": "lever",
    #     "api_url": "https://jobs.lever.co/another-slug",
    #     "company_slug": "another-slug",
    #     "payload": {},
    #     "job_link_template": None,
    #     "headers": {
    #         "Accept": "text/html",
    #         "User-Agent": "Mozilla/5.0 ...",
    #     },
    # },

    # ══════════════════════════════════════════════════════════════════════════════
    #  ASHBY  — https://jobs.ashbyhq.com/<company_slug>
    #  To add another Ashby company: copy a block, change name & company_slug.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Firsthand",
        "platform": "ashby",
        "company_slug": "firsthand",
    },
    {
        "name": "Titan",
        "platform": "ashby",
        "company_slug": "titan",
    },
    {
        "name": "Didero",
        "platform": "ashby",
        "company_slug": "didero",
    },
    {
        "name": "Ellipsis Labs",
        "platform": "ashby",
        "company_slug": "ellipsislabs",
    },
    {
        "name": "Radai",
        "platform": "ashby",
        "company_slug": "radai",
    },
    {
        "name": "Merciv",
        "platform": "ashby",
        "company_slug": "merciv",
    },
    {
        "name": "Reflection AI",
        "platform": "ashby",
        "company_slug": "reflectionai",
    },
    {
        "name": "Wirescreen",
        "platform": "ashby",
        "company_slug": "wirescreen",
    },
    {
        "name": "Yotta",
        "platform": "ashby",
        "company_slug": "yotta",
    },
    {
        "name": "The Zebra",
        "platform": "ashby",
        "company_slug": "The Zebra",
    },
    {
        "name": "Volt AI",
        "platform": "ashby",
        "company_slug": "voltai.careers",
    },
    {
        "name": "Retell AI",
        "platform": "ashby",
        "company_slug": "retell-ai",
    },
    {
        "name": "Arlo",
        "platform": "ashby",
        "company_slug": "Arlo",
    },
    {
        "name": "Avida",
        "platform": "ashby",
        "company_slug": "avida",
    },
    {
        "name": "Gamma",
        "platform": "ashby",
        "company_slug": "gamma",
    },
    {
        "name": "Granica",
        "platform": "ashby",
        "company_slug": "granica",
    },
    {
        "name": "Falconer",
        "platform": "ashby",
        "company_slug": "falconer",
    },
    {
        "name": "Mirage",
        "platform": "ashby",
        "company_slug": "mirage",
    },
    {
        "name": "Tessera Labs",
        "platform": "ashby",
        "company_slug": "tessera-labs",
    },
    {
        "name": "Heirloom Carbon",
        "platform": "ashby",
        "company_slug": "heirloomcarbon",
    },
    {
        "name": "Mosaic",
        "platform": "ashby",
        "company_slug": "mosaic",
    },
    {
        "name": "Creatify",
        "platform": "ashby",
        "company_slug": "creatify",
    },
    {
        "name": "Extend",
        "platform": "ashby",
        "company_slug": "extend",
    },
    {
        "name": "Apiphany",
        "platform": "ashby",
        "company_slug": "Apiphany",
    },
    {
        "name": "Maximus Tribe",
        "platform": "ashby",
        "company_slug": "maximustribe",
    },
    {
        "name": "Poshmark",
        "platform": "ashby",
        "company_slug": "poshmark",
    },
    {
        "name": "Regent",
        "platform": "ashby",
        "company_slug": "regent",
    },
    {
        "name": "Distyl",
        "platform": "ashby",
        "company_slug": "Distyl",
    },
    {
        "name": "Baseten",
        "platform": "ashby",
        "company_slug": "baseten",
    },
    {
        "name": "Astronomer",
        "platform": "ashby",
        "company_slug": "astronomer",
    },
    {
        "name": "Opus Training",
        "platform": "ashby",
        "company_slug": "opus-training",
    },
    {
        "name": "Dex",
        "platform": "ashby",
        "company_slug": "dex",
    },
    {
        "name": "Anyscale",
        "platform": "ashby",
        "company_slug": "anyscale",
    },
    {
        "name": "Apple",
        "platform": "apple",
        "company_slug": "apple",
    },
    {
        "name": "Bland",
        "platform": "ashby",
        "company_slug": "bland",
    },
    {
        "name": "Imprint",
        "platform": "ashby",
        "company_slug": "imprint",
    },
    {
        "name": "Astera",
        "platform": "ashby",
        "company_slug": "astera",
    },
    {
        "name": "Etched",
        "platform": "ashby",
        "company_slug": "etched",
    },
    {
        "name": "Hayden AI",
        "platform": "ashby",
        "company_slug": "haydenai",
    },
    {
        "name": "Knowtex",
        "platform": "ashby",
        "company_slug": "knowtex",
    },
    {
        "name": "Numeric",
        "platform": "ashby",
        "company_slug": "numeric",
    },
    {
        "name": "Lynk",
        "platform": "ashby",
        "company_slug": "Lynk",
    },
    {
        "name": "Parafin",
        "platform": "ashby",
        "company_slug": "parafin",
    },
    {
        "name": "Cleric",
        "platform": "ashby",
        "company_slug": "cleric",
    },
    {
        "name": "Harmonic",
        "platform": "ashby",
        "company_slug": "Harmonic",
    },
    {
        "name": "LG Ads",
        "platform": "ashby",
        "company_slug": "lgads",
    },
    {
        "name": "Raspberry",
        "platform": "ashby",
        "company_slug": "raspberry",
    },
    {
        "name": "Whatnot",
        "platform": "ashby",
        "company_slug": "whatnot",
    },
    {
        "name": "Fastino AI",
        "platform": "ashby",
        "company_slug": "fastino-ai",
    },
    {
        "name": "Pinecone",
        "platform": "ashby",
        "company_slug": "pinecone",
    },
    {
        "name": "Jerry.ai",
        "platform": "ashby",
        "company_slug": "Jerry.ai",
    },
    {
        "name": "Knit AI",
        "platform": "ashby",
        "company_slug": "knit-ai",
    },
    {
        "name": "Blacksmith",
        "platform": "ashby",
        "company_slug": "Blacksmith",
    },
    {
        "name": "Acorns",
        "platform": "ashby",
        "company_slug": "Acorns",
    },
    {
        "name": "Comfy.org",
        "platform": "ashby",
        "company_slug": "comfy-org",
    },
    {
        "name": "Maxima",
        "platform": "ashby",
        "company_slug": "Maxima",
    },
    {
        "name": "Delphi",
        "platform": "ashby",
        "company_slug": "delphi",
    },
    {
        "name": "Dexmate",
        "platform": "ashby",
        "company_slug": "dexmate",
    },
    {
        "name": "Snowflake",
        "platform": "ashby",
        "company_slug": "snowflake",
    },
    {
        "name": "Tuesday Lab",
        "platform": "ashby",
        "company_slug": "tuesday-lab",
    },
    {
        "name": "Ambient.ai",
        "platform": "ashby",
        "company_slug": "ambient.ai",
    },
    {
        "name": "Asimov",
        "platform": "ashby",
        "company_slug": "asimov",
    },
    {
        "name": "Coris",
        "platform": "ashby",
        "company_slug": "coris",
    },
    {
        "name": "Physical Intelligence",
        "platform": "ashby",
        "company_slug": "physicalintelligence",
    },
    {
        "name": "FAR.AI",
        "platform": "ashby",
        "company_slug": "far.ai",
    },
    {
        "name": "Genies",
        "platform": "ashby",
        "company_slug": "genies",
    },
    {
        "name": "Crusoe",
        "platform": "ashby",
        "company_slug": "crusoe",
    },
    {
        "name": "Hippocratic AI",
        "platform": "ashby",
        "company_slug": "Hippocratic AI",
    },
    {
        "name": "Iota Biosciences",
        "platform": "ashby",
        "company_slug": "iota-bio",
    },
    {
        "name": "Patreon",
        "platform": "ashby",
        "company_slug": "patreon",
    },
    {
        "name": "SDSC",
        "platform": "ashby",
        "company_slug": "sdsc",
    },
    {
        "name": "WindBorne Systems",
        "platform": "ashby",
        "company_slug": "windborne-systems",
    },
    {
        "name": "Airbyte",
        "platform": "ashby",
        "company_slug": "airbyte",
    },
    {
        "name": "Noetica",
        "platform": "ashby",
        "company_slug": "noetica",
    },
    {
        "name": "Clasp",
        "platform": "ashby",
        "company_slug": "clasp",
    },
    {
        "name": "Eigen Labs",
        "platform": "ashby",
        "company_slug": "eigen-labs",
    },
    {
        "name": "Helm.ai",
        "platform": "ashby",
        "company_slug": "helm-ai",
    },
    {
        "name": "Primer",
        "platform": "ashby",
        "company_slug": "primer",
    },
    {
        "name": "Motional",
        "platform": "greenhouse",
        "company_slug": "motional",
    },
    {
        "name": "Twelve Labs",
        "platform": "ashby",
        "company_slug": "twelve-labs",
    },
    {
        "name": "Anything",
        "platform": "ashby",
        "company_slug": "anything",
    },
    {
        "name": "UnitX Labs",
        "platform": "ashby",
        "company_slug": "unitxlabs",
    },
    {
        "name": "Fourier",
        "platform": "ashby",
        "company_slug": "fourier",
    },
    {
        "name": "Rally UXR",
        "platform": "ashby",
        "company_slug": "rallyuxr",
    },
    {
        "name": "Rescale",
        "platform": "ashby",
        "company_slug": "rescale",
    },
    {
        "name": "Decagon",
        "platform": "ashby",
        "company_slug": "decagon",
    },
    {
        "name": "Socure",
        "platform": "ashby",
        "company_slug": "socure",
    },
    {
        "name": "Grindr LLC",
        "platform": "ashby",
        "company_slug": "grindr llc",
    },
    {
        "name": "BrainCo",
        "platform": "ashby",
        "company_slug": "brainco",
    },
    {
        "name": "CodaMetrix",
        "platform": "ashby",
        "company_slug": "codametrix",
    },
    {
        "name": "Nightfall AI",
        "platform": "ashby",
        "company_slug": "nightfall-ai",
    },
    {
        "name": "Ema",
        "platform": "ashby",
        "company_slug": "ema",
    },
    {
        "name": "Voxel",
        "platform": "ashby",
        "company_slug": "voxel",
    },
    {
        "name": "EvenUp",
        "platform": "ashby",
        "company_slug": "evenup",
    },
    {
        "name": "EliseAI",
        "platform": "ashby",
        "company_slug": "eliseai",
    },
    {
        "name": "Benchling",
        "platform": "ashby",
        "company_slug": "benchling",
    },
    {
        "name": "Reevo",
        "platform": "ashby",
        "company_slug": "reevo",
    },
    {
        "name": "Fieldguide",
        "platform": "ashby",
        "company_slug": "fieldguide",
    },
    {
        "name": "Cohere",
        "platform": "ashby",
        "company_slug": "cohere",
    },
    {
        "name": "8VC",
        "platform": "ashby",
        "company_slug": "8vc",
    },
    {
        "name": "Illumio",
        "platform": "ashby",
        "company_slug": "illumio",
    },

    # {
    #     "name": "Another Ashby Company",
    #     "platform": "ashby",
    #     "api_url": "https://jobs.ashbyhq.com/another-slug",
    #     "company_slug": "another-slug",
    #     "payload": {},
    #     "job_link_template": None,
    #     "headers": {
    #         "Accept": "text/html",
    #         "User-Agent": "Mozilla/5.0 ...",
    #     },
    # },

    # ══════════════════════════════════════════════════════════════════════════════
    #  YC (WORK AT A STARTUP)  — https://www.ycombinator.com/companies/<slug>/jobs
    #  To add another YC company: copy a block, change name & company_slug.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Pax",
        "platform": "yc_waas",
        "company_slug": "pax",
    },
    {
        "name": "TryCardinal AI",
        "platform": "yc_waas",
        "company_slug": "trycardinal-ai",
    },
    {
        "name": "Forge",
        "platform": "yc_waas",
        "company_slug": "forge",
    },
    # {
    #     "name": "Another YC Company",
    #     "platform": "yc_waas",
    #     "api_url": "https://www.ycombinator.com/companies/another-slug/jobs",
    #     "company_slug": "another-slug",
    #     "payload": {},
    #     "job_link_template": None,
    #     "headers": {
    #         "Accept": "text/html",
    #         "User-Agent": "Mozilla/5.0 ...",
    #     },
    # },

    # ══════════════════════════════════════════════════════════════════════════════
    #  GREENHOUSE  — https://boards-api.greenhouse.io/v1/boards/<slug>/jobs
    #  To add another Greenhouse company: copy a block, change name & company_slug.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Skild AI",
        "platform": "greenhouse",
        "company_slug": "skildai-careers",
    },
    {
        "name": "QuinStreet",
        "platform": "greenhouse",
        "company_slug": "quinstreet",
    },
    {
        "name": "Coinbase",
        "platform": "greenhouse",
        "company_slug": "coinbase",
    },
    {
        "name": "InvoiceCloud",
        "platform": "greenhouse",
        "company_slug": "invoicecloud",
    },
    {
        "name": "Databricks",
        "platform": "greenhouse",
        "company_slug": "databricks",
    },
    {
        "name": "Extend",
        "platform": "greenhouse",
        "company_slug": "extend",
    },
    {
        "name": "Actively AI",
        "platform": "greenhouse",
        "company_slug": "activelyai",
    },
    {
        "name": "Amplitude",
        "platform": "greenhouse",
        "company_slug": "amplitude",
    },
    {
        "name": "MobilityWare",
        "platform": "greenhouse",
        "company_slug": "mobilityware",
    },
    {
        "name": "PathAI",
        "platform": "greenhouse",
        "company_slug": "pathai",
    },
    {
        "name": "Aviatrix",
        "platform": "greenhouse",
        "company_slug": "aviatrix",
    },
    {
        "name": "Viant Technology",
        "platform": "greenhouse",
        "company_slug": "vianttechnology",
    },
    {
        "name": "Cambridge Mobile Telematics",
        "platform": "greenhouse",
        "company_slug": "cambridgemobiletelematics",
    },
    {
        "name": "Parallel",
        "platform": "greenhouse",
        "company_slug": "parallel",
    },
    {
        "name": "Vatic Labs",
        "platform": "greenhouse",
        "company_slug": "vaticlabs",
    },
    {
        "name": "AppLovin",
        "platform": "greenhouse",
        "company_slug": "applovin",
    },
    {
        "name": "MatX",
        "platform": "greenhouse",
        "company_slug": "matx",
    },
    {
        "name": "Vilya",
        "platform": "greenhouse",
        "company_slug": "vilya",
    },
    {
        "name": "HeyGen",
        "platform": "greenhouse",
        "company_slug": "heygen",
    },
    {
        "name": "Cognitiv",
        "platform": "greenhouse",
        "company_slug": "cognitiv",
    },
    {
        "name": "Apptronik",
        "platform": "greenhouse",
        "company_slug": "apptronik",
    },
    {
        "name": "EarnIn",
        "platform": "greenhouse",
        "company_slug": "earnin",
    },
    {
        "name": "Sirona Medical",
        "platform": "greenhouse",
        "company_slug": "sironamedical",
    },
    {
        "name": "Flamingo",
        "platform": "greenhouse",
        "company_slug": "flamingo",
    },
    {
        "name": "SoFi",
        "platform": "greenhouse",
        "company_slug": "sofi",
    },
    {
        "name": "Rhombus Power",
        "platform": "greenhouse",
        "company_slug": "rhombuspower",
    },
    {
        "name": "Labelbox",
        "platform": "greenhouse",
        "company_slug": "labelbox",
    },
    {
        "name": "Earli",
        "platform": "greenhouse",
        "company_slug": "earli",
    },
    {
        "name": "Eudia",
        "platform": "greenhouse",
        "company_slug": "eudia",
    },
    {
        "name": "IXL Learning",
        "platform": "greenhouse",
        "company_slug": "ixllearning",
    },
    {
        "name": "Arcaea",
        "platform": "greenhouse",
        "company_slug": "arcaea",
    },
    {
        "name": "Pilot",
        "platform": "greenhouse",
        "company_slug": "pilothq",
    },
    {
        "name": "AEye, Inc.",
        "platform": "greenhouse",
        "company_slug": "aeyeinc",
    },
    {
        "name": "Bracebridge Capital",
        "platform": "greenhouse",
        "company_slug": "bracebridgecapital",
    },
    {
        "name": "Quilt",
        "platform": "greenhouse",
        "company_slug": "quilt",
    },
    {
        "name": "Moloco",
        "platform": "greenhouse",
        "company_slug": "moloco",
    },
    {
        "name": "Nextdoor",
        "platform": "greenhouse",
        "company_slug": "nextdoor",
    },
    {
        "name": "Brain Corporation",
        "platform": "greenhouse",
        "company_slug": "braincorporation",
    },
    {
        "name": "Sumo Logic",
        "platform": "greenhouse",
        "company_slug": "sumologic",
    },
    {
        "name": "Efficient Computer",
        "platform": "greenhouse",
        "company_slug": "efficientcomputer",
    },
    {
        "name": "Cresta",
        "platform": "greenhouse",
        "company_slug": "cresta",
    },
    {
        "name": "Known",
        "platform": "greenhouse",
        "company_slug": "known",
    },

    {
        "name": "Walleye Capital - External Students",
        "platform": "greenhouse",
        "company_slug": "walleyecapital-external-students",
    },
    {
        "name": "Walleye Capital - External Full Time",
        "platform": "greenhouse",
        "company_slug": "walleyecapital-external-fulltime",
    },
    {
        "name": "Aarki",
        "platform": "greenhouse",
        "company_slug": "aarkiinc",
    },
    {
        "name": "RoboForce",
        "platform": "greenhouse",
        "company_slug": "roboforce",
    },
    {
        "name": "Torc Robotics",
        "platform": "greenhouse",
        "company_slug": "torcrobotics",
    },
    {
        "name": "Argmax",
        "platform": "greenhouse",
        "company_slug": "argmax",
    },
    {
        "name": "Axle",
        "platform": "greenhouse",
        "company_slug": "axle",
    },
    {
        "name": "Baya Systems",
        "platform": "greenhouse",
        "company_slug": "bayasystems",
    },
    {
        "name": "Altruist",
        "platform": "greenhouse",
        "company_slug": "altruist",
    },
    {
        "name": "Discord",
        "platform": "greenhouse",
        "company_slug": "discord",
    },
    {
        "name": "Altos Labs",
        "platform": "greenhouse",
        "company_slug": "altoslabs",
    },
    {
        "name": "Blockchain.com",
        "platform": "greenhouse",
        "company_slug": "blockchain",
    },
    {
        "name": "Jump Crypto",
        "platform": "greenhouse",
        "company_slug": "jumpcrypto",
    },
    {
        "name": "Delart",
        "platform": "greenhouse",
        "company_slug": "delartech",
    },
    {
        "name": "Aurora Innovation",
        "platform": "greenhouse",
        "company_slug": "aurorainnovation",
    },
    {
        "name": "Layer Health",
        "platform": "greenhouse",
        "company_slug": "layerhealth",
    },
    {
        "name": "Twitch",
        "platform": "greenhouse",
        "company_slug": "twitch",
    },
    {
        "name": "Glean",
        "platform": "greenhouse",
        "company_slug": "gleanwork",
    },
    {
        "name": "Moveworks",
        "platform": "greenhouse",
        "company_slug": "moveworks",
    },
    {
        "name": "Affirm",
        "platform": "greenhouse",
        "company_slug": "affirm",
    },
    {
        "name": "Reddit",
        "platform": "greenhouse",
        "company_slug": "reddit",
    },
    {
        "name": "Lyft",
        "platform": "greenhouse",
        "company_slug": "lyft",
    },
    {
        "name": "Applied Intuition",
        "platform": "greenhouse",
        "company_slug": "appliedintuition",
    },
    {
        "name": "Scale AI",
        "platform": "greenhouse",
        "company_slug": "scaleai",
    },
    {
        "name": "Pure Storage",
        "platform": "greenhouse",
        "company_slug": "purestorage",
    },
    {
        "name": "Otter.ai",
        "platform": "greenhouse",
        "company_slug": "otterai",
    },
    {
        "name": "Wing",
        "platform": "greenhouse",
        "company_slug": "wing",
    },
    {
        "name": "GoMaestro",
        "platform": "greenhouse",
        "company_slug": "gomaestro",
    },
    {
        "name": "Align",
        "platform": "greenhouse",
        "company_slug": "align46",
    },
    {
        "name": "Gotion",
        "platform": "greenhouse",
        "company_slug": "gotion",
    },
    {
        "name": "EnCharge AI",
        "platform": "greenhouse",
        "company_slug": "enchargeai36",
    },
    {
        "name": "EvolutionIQ",
        "platform": "greenhouse",
        "company_slug": "evolutioniq",
    },
    {
        "name": "Highnote",
        "platform": "greenhouse",
        "company_slug": "highnote",
    },
    {
        "name": "Chicago Trading Company",
        "platform": "greenhouse",
        "company_slug": "chicagotrading",
    },
    {
        "name": "Airbnb",
        "platform": "greenhouse",
        "company_slug": "airbnb",
    },
    {
        "name": "Schonfeld",
        "platform": "greenhouse",
        "company_slug": "schonfeld",
    },
    {
        "name": "Inorsa",
        "platform": "greenhouse",
        "company_slug": "inorsa",
    },
    {
        "name": "Medallion",
        "platform": "greenhouse",
        "company_slug": "medallionakafirstlayerai",
    },
    {
        "name": "NewsBreak",
        "platform": "greenhouse",
        "company_slug": "newsbreak",
    },
    {
        "name": "Waymo",
        "platform": "greenhouse",
        "company_slug": "waymo",
    },
    {
        "name": "Checkr",
        "platform": "greenhouse",
        "company_slug": "checkr",
    },
    {
        "name": "Airtable",
        "platform": "greenhouse",
        "company_slug": "airtable",
    },
    {
        "name": "Resonate",
        "platform": "greenhouse",
        "company_slug": "resonate",
    },
    {
        "name": "Ampersand",
        "platform": "greenhouse",
        "company_slug": "amperesand",
    },
    {
        "name": "Array",
        "platform": "greenhouse",
        "company_slug": "array",
    },
    {
        "name": "ElevateBio",
        "platform": "greenhouse",
        "company_slug": "elevatebio",
    },
    {
        "name": "Federato",
        "platform": "greenhouse",
        "company_slug": "federato",
    },
    {
        "name": "SambaNova Systems",
        "platform": "greenhouse",
        "company_slug": "sambanovasystems",
    },
    {
        "name": "Outrider",
        "platform": "greenhouse",
        "company_slug": "outrider",
    },
    {
        "name": "Geneva Trading",
        "platform": "greenhouse",
        "company_slug": "genevatrading",
    },
    {
        "name": "Asana",
        "platform": "greenhouse",
        "company_slug": "asana",
    },
    {
        "name": "Guidepoint",
        "platform": "greenhouse",
        "company_slug": "guidepoint",
    },
    {
        "name": "Evolver",
        "platform": "greenhouse",
        "company_slug": "evolver",
    },
    {
        "name": "Diligent Robotics",
        "platform": "greenhouse",
        "company_slug": "diligentrobotics",
    },
    {
        "name": "HubSpot",
        "platform": "greenhouse",
        "company_slug": "hubspotjobs",
    },
    {
        "name": "DoorDash",
        "platform": "greenhouse",
        "company_slug": "doordashusa",
    },
    {
        "name": "Nuro",
        "platform": "greenhouse",
        "company_slug": "nuro",
    },
    {
        "name": "Snorkel AI",
        "platform": "greenhouse",
        "company_slug": "snorkelai",
    },
    {
        "name": "Murj",
        "platform": "greenhouse",
        "company_slug": "murj",
    },
    {
        "name": "RA Capital Management LLC",
        "platform": "greenhouse",
        "company_slug": "racapitalmanagementllc",
    },
    {
        "name": "Kikoff",
        "platform": "greenhouse",
        "company_slug": "kikoff",
    },
    {
        "name": "Cohere Health",
        "platform": "greenhouse",
        "company_slug": "coherehealth",
    },
    {
        "name": "Temporal Technologies",
        "platform": "greenhouse",
        "company_slug": "temporaltechnologies",
    },
    {
        "name": "Together AI",
        "platform": "greenhouse",
        "company_slug": "togetherai",
    },
    {
        "name": "Typeface",
        "platform": "greenhouse",
        "company_slug": "typeface",
    },
    {
        "name": "You.com",
        "platform": "greenhouse",
        "company_slug": "youcom",
    },
    {
        "name": "SirenOpt",
        "platform": "greenhouse",
        "company_slug": "sirenopt",
    },
    {
        "name": "Evolutionary Scale",
        "platform": "greenhouse",
        "company_slug": "evolutionaryscale",
    },
    {
        "name": "Hume AI",
        "platform": "greenhouse",
        "company_slug": "humeai",
    },
    {
        "name": "Tessera Therapeutics",
        "platform": "greenhouse",
        "company_slug": "tesseratherapeutics",
    },
    {
        "name": "Voyager Therapeutics",
        "platform": "greenhouse",
        "company_slug": "voyagertherapeutics",
    },
    {
        "name": "Wholesail",
        "platform": "greenhouse",
        "company_slug": "wholesail",
    },
    {
        "name": "Samaya AI",
        "platform": "greenhouse",
        "company_slug": "samayaai",
    },
    {
        "name": "Five Rings LLC",
        "platform": "greenhouse",
        "company_slug": "fiveringsllc",
    },
    {
        "name": "Pinterest",
        "platform": "greenhouse",
        "company_slug": "pinterest",
    },
    {
        "name": "Cerebras Systems",
        "platform": "greenhouse",
        "company_slug": "cerebrassystems",
    },
    {
        "name": "Stripe",
        "platform": "greenhouse",
        "company_slug": "stripe",
    },
    {
        "name": "Tatari",
        "platform": "greenhouse",
        "company_slug": "tatari",
    },
    {
        "name": "Hover",
        "platform": "greenhouse",
        "company_slug": "hover",
    },
    {
        "name": "Lunar Energy",
        "platform": "greenhouse",
        "company_slug": "lunarenergy",
    },
    {
        "name": "Modernize",
        "platform": "greenhouse",
        "company_slug": "modernize",
    },
    {
        "name": "EverQuote",
        "platform": "greenhouse",
        "company_slug": "everquote",
    },
    {
        "name": "Lila Sciences",
        "platform": "greenhouse",
        "company_slug": "lilasciences",
    },
    {
        "name": "Merge",
        "platform": "greenhouse",
        "company_slug": "merge",
    },
    {
        "name": "Ownwell",
        "platform": "greenhouse",
        "company_slug": "ownwell",
    },
    {
        "name": "Naughty Dog",
        "platform": "greenhouse",
        "company_slug": "naughtydog",
    },
    {
        "name": "Sony Interactive Entertainment",
        "platform": "greenhouse",
        "company_slug": "sonyinteractiveentertainmentglobal",
    },
    {
        "name": "Team LFG",
        "platform": "greenhouse",
        "company_slug": "teamlfg",
    },
    {
        "name": "Bungie",
        "platform": "greenhouse",
        "company_slug": "bungie",
    },
    {
        "name": "Insomniac",
        "platform": "greenhouse",
        "company_slug": "insomniac",
    },
    {
        "name": "Eikon Therapeutics",
        "platform": "greenhouse",
        "company_slug": "eikontherapeutics",
    },

    # ══════════════════════════════════════════════════════════════════════════════
    #  DOVER  — https://app.dover.com/api/v1/job-groups/<group_id>/job-groups
    #  To add another Dover company: copy a block, change name, slug & group_id.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Henry",
        "platform": "dover",
        "company_slug": "henry",
        "dover_group_id": "31981526-8af9-4a89-9f71-c96ef7f1cb5f",
    },
    {
        "name": "Stairwell",
        "platform": "dover",
        "company_slug": "stairwell",
        "dover_group_id": "12d9dec9-326d-4502-b26d-53d403ace6c8",
    },
    {
        "name": "Helaina",
        "platform": "dover",
        "company_slug": "helaina",
        "dover_group_id": "8b11051e-e136-47ba-86b1-3bd645eee5bf",
    },
    {
        "name": "TinyFish",
        "platform": "dover",
        "company_slug": "tinyfish",
        "dover_group_id": "1499366e-a68d-43f0-91e2-bc016d9eb5ee",
    },
    {
        "name": "Dots",
        "platform": "dover",
        "company_slug": "dots",
        "dover_group_id": "17fb757d-9db5-4181-a891-53dc6b1d2fc9",
    },
    {
        "name": "CreateMe Technologies, Inc.",
        "platform": "dover",
        "company_slug": "createme-technologies-inc",
        "dover_group_id": "08fa6161-f59a-43eb-8035-0b8acebac5af",
    },


    # ══════════════════════════════════════════════════════════════════════════════
    #  GEM  — https://jobs.gem.com/api/public/graphql/batch
    #  To add another Gem company: copy a block, change name & company_slug.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Multiscale AI",
        "platform": "gem",
        "api_url": "https://jobs.gem.com/api/public/graphql/batch",
        "company_slug": "multiscale-ai",
    },
    {
        "name": "Kumo AI",
        "platform": "gem",
        "api_url": "https://jobs.gem.com/api/public/graphql/batch",
        "company_slug": "kumo-ai",
    },
    {
        "name": "Doowii",
        "platform": "gem",
        "api_url": "https://jobs.gem.com/api/public/graphql/batch",
        "company_slug": "doowii",
    },
    {
        "name": "Luma Labs AI",
        "platform": "gem",
        "api_url": "https://jobs.gem.com/api/public/graphql/batch",
        "company_slug": "lumalabs-ai",
    },
    {
        "name": "Modular",
        "platform": "gem",
        "company_slug": "modular",
    },

    # ══════════════════════════════════════════════════════════════════════════════
    #  WORKDAY  — https://<target>.wd1.myworkdayjobs.com/wday/cxs/<tenant>/<site>/jobs
    #  To add another Workday company: copy a block, change url and payload if needed.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Sony Global",
        "platform": "workday",
        "api_url": "https://sonyglobal.wd1.myworkdayjobs.com/wday/cxs/sonyglobal/SonyGlobalCareers/jobs",
        "company_slug": "SonyGlobal",
        "payload": {
            "appliedFacets": {
                "locationCountry": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "KLA",
        "platform": "workday",
        "api_url": "https://kla.wd1.myworkdayjobs.com/wday/cxs/kla/Search/jobs",
        "company_slug": "Search",
        "payload": {
            "appliedFacets": {
                "Country": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "RELX",
        "platform": "workday",
        "api_url": "https://relx.wd3.myworkdayjobs.com/wday/cxs/relx/relx/jobs",
        "company_slug": "relx",
        "payload": {
            "appliedFacets": {
                "Country___Territory": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Magnite",
        "platform": "workday",
        "api_url": "https://osv-rubicon.wd5.myworkdayjobs.com/wday/cxs/osv_rubicon/MagniteCareers/jobs",
        "company_slug": "MagniteCareers",
        "payload": {
            "appliedFacets": {
                "locationCountry": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Comcast",
        "platform": "workday",
        "api_url": "https://comcast.wd5.myworkdayjobs.com/wday/cxs/comcast/Comcast_Careers/jobs",
        "company_slug": "Comcast_Careers",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "TIBCO",
        "platform": "workday",
        "api_url": "https://tibco.wd5.myworkdayjobs.com/wday/cxs/tibco/cloud_software_group/jobs",
        "company_slug": "cloud_software_group",
        "payload": {
            "appliedFacets": {
                "locationCountry": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Zillow",
        "platform": "workday",
        "api_url": "https://zillow.wd5.myworkdayjobs.com/wday/cxs/zillow/Zillow_Group_External/jobs",
        "company_slug": "Zillow_Group_External",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Intel",
        "platform": "workday",
        "api_url": "https://intel.wd1.myworkdayjobs.com/wday/cxs/intel/External/jobs",
        "company_slug": "External",
        "payload": {
            "appliedFacets": {
                "locations": [
                    "1e4a4eb3adf101888ff41a77bf81a2cf",
                    "1e4a4eb3adf101b8aec18a77bf810dd0",
                    "1e4a4eb3adf1018c4bf78f77bf8112d0",
                    "1e4a4eb3adf1019ec42cde77bf8158d0",
                    "1e4a4eb3adf10129d05fe377bf815dd0",
                    "1e4a4eb3adf10118b1dfe877bf8162d0",
                    "1e4a4eb3adf101989587fd77bf8176d0",
                    "da6b8032b879100204a63a809f6c0000",
                    "1e4a4eb3adf10146fd5c5276bf81eece",
                    "1e4a4eb3adf1011246675c76bf81f8ce",
                    "0741efd9f02e01994a3c9ca2ae078199",
                    "1e4a4eb3adf1016541777876bf8111cf",
                    "1e4a4eb3adf101fa2a777d76bf8116cf",
                    "1e4a4eb3adf10174f0548376bf811bcf",
                    "1e4a4eb3adf101cc4e292078bf8199d0"
                ]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Caterpillar",
        "platform": "workday",
        "api_url": "https://cat.wd5.myworkdayjobs.com/wday/cxs/cat/CaterpillarCareers/jobs",
        "company_slug": "CaterpillarCareers",
        "payload": {
            "appliedFacets": {
                "locationCountry": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Allstate",
        "platform": "workday",
        "api_url": "https://allstate.wd5.myworkdayjobs.com/wday/cxs/allstate/allstate_careers/jobs",
        "company_slug": "allstate_careers",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Cisco",
        "platform": "workday",
        "api_url": "https://cisco.wd5.myworkdayjobs.com/wday/cxs/cisco/Cisco_Careers/jobs",
        "company_slug": "Cisco_Careers",
        "payload": {
            "appliedFacets": {
                "locations": [
                    "026fa05becb01001f50ec27154020000",
                    "202bf7dfec311001f4d2314e95b30000",
                    "2ad3a2cf32881001f4e0abd524550000",
                    "3e81422748f91001f4f96d9b9b340000",
                    "1cf8ea09530d1001f4d035f0cd140000",
                    "711bab74a75d1001f4ff16b70ac00000",
                    "16c252727cc710011aafde4224d90000",
                    "41e5bb1cc4b710011a9977b49fca0000",
                    "9f4672605c9810011a9999dc9e590000",
                    "07393271a70110011acc32b6a7ac0000",
                    "f75949b114e610011ab526deaa580000",
                    "76e3110fe48110011ad8d3e50de40000",
                    "76e3110fe48110011ad8dfe78e090000",
                    "85cf476a7b0310011acaf55d70a60000",
                    "0aec87b531dc10011aa41c286ffc0000",
                    "c9c76db7a89410011a9f04a8867d0000",
                    "c9c76db7a89410011a9f10bd68f30000",
                    "9f4672605c9810011a9a0ad5e99c0000",
                    "767c8ccb186510011ac4e78dda0a0000",
                    "9f4672605c9810011a9a237d99950000",
                    "f43cf336356510011ac842676f380000",
                    "16c252727cc710011ab09771eb050000",
                    "41e5bb1cc4b710011a9a4a89d9930000",
                    "a03bc7deb89810011a9f3ddae50e0000",
                    "120017fcd3a110011ac27aaf1e640000",
                    "f75949b114e610011ab5edd1f9240000",
                    "f43cf336356510011ac8986838630000",
                    "9f4672605c9810011a9a981870d50000",
                    "16c252727cc710011ab0f799c2740000",
                    "76e3110fe48110011ad9c19912050000",
                    "f43cf336356510011ac8cc2631fa0000",
                    "120017fcd3a110011ac2d7bc4da70000",
                    "a03bc7deb89810011a9fb8e820e40000",
                    "c9c76db7a89410011a9ff806a8f00000",
                    "41e5bb1cc4b710011a9aecc6e3b40000",
                    "07393271a70110011acd8b130b460000",
                    "41e5bb1cc4b710011a9b06a0e9c60000",
                    "07393271a70110011acda328fea20000",
                    "16c252727cc710011ab1796748130000",
                    "120017fcd3a110011ac33d2a80e30000",
                    "a03bc7deb89810011aa01d2813510000",
                    "120017fcd3a110011ac3565e96c10000",
                    "0aec87b531dc10011aa58dee7c810000",
                    "85cf476a7b0310011acc8d02c98d0000",
                    "9f4672605c9810011a9b653bf39f0000",
                    "767c8ccb186510011ac654bc518e0000",
                    "9f4672605c9810011a9b90975dac0000",
                    "16c252727cc710011ab1f062f3f10000",
                    "c9c76db7a89410011aa0bae266a50000",
                    "0aec87b531dc10011aa5eafa9f350000",
                    "07393271a70110011ace4d38aeae0000",
                    "0aec87b531dc10011aa6043183b50000",
                    "0aec87b531dc10011aa6129ba8e80000",
                    "f75949b114e610011ab75ab79fcf0000",
                    "f75949b114e610011ab76757014a0000",
                    "f75949b114e610011ab7736641b50000",
                    "4f0d32a779431001f4f3781617470000",
                    "2ad3a2cf32881001f4ddb512cabb0000",
                    "202bf7dfec311001f4d0b727fe0a0000",
                    "0696c83bbe641001f4f965824e730000",
                    "3e81422748f91001f4fa5333c8820000",
                    "202bf7dfec311001f4cf169c16ca0000",
                    "1cf8ea09530d1001f4c77fd260d60000",
                    "4f0d32a779431001f4eabc51c2700000",
                    "202bf7dfec311001f4d7f15088fe0000",
                    "1cf8ea09530d1001f4d21c3cc25d0000",
                    "026fa05becb01001f50c883cc6c40000",
                    "6bed8334bf4b1001f4fdd3d992960000",
                    "4f0d32a779431001f4f7d1448cb50000",
                    "662e524adea41001f4d7716703030000",
                    "0696c83bbe641001f4f3d7a6de5f0000",
                    "662e524adea41001f4dcfea85ecf0000",
                    "711bab74a75d1001f4f82908e21a0000",
                    "6bed8334bf4b1001f4f10c6d8cb80000",
                    "0d39a3a581dc1001f8e96b8048ec0000",
                    "3dbd26f9e73e1001f4e37e013e710000",
                    "2ad3a2cf32881001f4dfb0eeed360000",
                    "3e81422748f91001f5022d9da1780000",
                    "3419053a4e7d1001f4efb33b14a00000",
                    "3e81422748f91001f50239086c470000",
                    "026fa05becb01001f50e26b98dea0000",
                    "026fa05becb01001f50dd7fc9b2c0000",
                    "711bab74a75d1001f50414301c290000",
                    "4f0d32a779431001f4ec3742af310000",
                    "3419053a4e7d1001f4f5b35052fc0000",
                    "3e81422748f91001f50372a137ed0000",
                    "026fa05becb01001f513f4f4a9760000",
                    "3e81422748f91001f5024e0d80fe0000",
                    "ef8a5a22403d1001f50ad842ae690000",
                    "0696c83bbe641001f4f4b5dfc4b40000",
                    "026fa05becb01001f50741b8c9bb0000",
                    "2ad3a2cf32881001f4e62f377e620000",
                    "8676de3331b41001f4f1f2fd68500000",
                    "1cf8ea09530d1001f4cd001d170e0000",
                    "6bed8334bf4b1001f4f6f55f6bb10000",
                    "026fa05becb01001f5146f132aae0000",
                    "202bf7dfec311001f4d0dc8cb51c0000",
                    "3419053a4e7d1001f4f66b18b30d0000",
                    "0d39a3a581dc1001f8ad3b56bb380000",
                    "0696c83bbe641001f4f3ae0809c20000",
                    "2ad3a2cf32881001f4e1001e9d490000",
                    "662e524adea41001f4d0d43d20c30000",
                    "1cf8ea09530d1001f4c74d49078d0000",
                    "ce4f9994607f1001f8c36c04f46a0000",
                    "711bab74a75d1001f4fdd2e809c00000",
                    "3e81422748f91001f5095990dee70000",
                    "4f0d32a779431001f4ec4d8058690000",
                    "3dbd26f9e73e1001f4ded910c5cd0000",
                    "711bab74a75d1001f4fe4e51c0c10000"
                ]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Adobe",
        "platform": "workday",
        "api_url": "https://adobe.wd5.myworkdayjobs.com/wday/cxs/adobe/external_experienced/jobs",
        "company_slug": "external_experienced",
        "payload": {
            "appliedFacets": {
                "locationCountry": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "NVIDIA",
        "platform": "workday",
        "api_url": "https://nvidia.wd5.myworkdayjobs.com/wday/cxs/nvidia/NVIDIAExternalCareerSite/jobs",
        "company_slug": "NVIDIAExternalCareerSite",
        "payload": {
            "appliedFacets": {
                "locationHierarchy1": ["2fcb99c455831013ea52fb338f2932d8"],
                "workerSubType": ["ab40a98049581037a3ada55b087049b7"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "HHMI",
        "platform": "workday",
        "api_url": "https://hhmi.wd1.myworkdayjobs.com/wday/cxs/hhmi/External/jobs",
        "company_slug": "External",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Elevance Health",
        "platform": "workday",
        "api_url": "https://elevancehealth.wd1.myworkdayjobs.com/wday/cxs/elevancehealth/ANT/jobs",
        "company_slug": "ANT",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Equifax",
        "platform": "workday",
        "api_url": "https://equifax.wd5.myworkdayjobs.com/wday/cxs/equifax/External/jobs",
        "company_slug": "External",
        "payload": {
            "appliedFacets": {
                "locationCountry": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Uniphore",
        "platform": "workday",
        "api_url": "https://uniphore.wd503.myworkdayjobs.com/wday/cxs/uniphore/Uniphore/jobs",
        "company_slug": "Uniphore",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "eBay",
        "platform": "workday",
        "api_url": "https://ebay.wd5.myworkdayjobs.com/wday/cxs/ebay/apply/jobs",
        "company_slug": "apply",
        "payload": {
            "appliedFacets": {
                "Location_Country": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
    "name": "Red Hat",
    "platform": "workday",
    "api_url": "https://redhat.wd5.myworkdayjobs.com/wday/cxs/redhat/jobs/jobs",
    "company_slug": "jobs",
    "payload": {
        "appliedFacets": {
            "a": ["bc33aa3152ec42d4995f4791a106ed09"]
        },
        "limit": 20,
        "offset": 0,
        "searchText": ""
        },
    },
    {
        "name": "Guidewire",
        "platform": "workday",
        "api_url": "https://guidewire.wd5.myworkdayjobs.com/wday/cxs/guidewire/external/jobs",
        "company_slug": "external",
        "payload": {
            "appliedFacets": {
                "locationCountry": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Symbotic",
        "platform": "workday",
        "api_url": "https://symbotic.wd504.myworkdayjobs.com/wday/cxs/symbotic/Symbotic/jobs",
        "company_slug": "Symbotic",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Eli Lilly",
        "platform": "workday",
        "api_url": "https://lilly.wd5.myworkdayjobs.com/wday/cxs/lilly/LLY/jobs",
        "company_slug": "LLY",
        "payload": {
            "appliedFacets": {
                "locationCountry": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Salesforce",
        "platform": "workday",
        "api_url": "https://salesforce.wd12.myworkdayjobs.com/wday/cxs/salesforce/Futureforce_NewGradRoles/jobs",
        "company_slug": "Futureforce_NewGradRoles",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Turo",
        "platform": "workday",
        "api_url": "https://turo.wd12.myworkdayjobs.com/wday/cxs/turo/Turo_careers/jobs",
        "company_slug": "Turo_careers",
        "payload": {
            "appliedFacets": {
                "locationCountry": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Micron",
        "platform": "workday",
        "api_url": "https://micron.wd1.myworkdayjobs.com/wday/cxs/micron/External/jobs",
        "company_slug": "External",
        "payload": {
            "appliedFacets": {
                "locations": [
                    "717498450a3c1000a046f319c4f90000",
                    "742d8e635fdb1000b75d0ece0a7c0000",
                    "bff7a31dbdd3012ecd327eb464018f08",
                    "bff7a31dbdd301ae0f4204b56401060a",
                    "e9193e109ea20101eaf0abc382f50000",
                    "bff7a31dbdd30192eb11f1b46401ca09",
                    "bff7a31dbdd301c26733fab46401e809",
                    "bff7a31dbdd3012b7c5faeb464010709",
                    "bff7a31dbdd30115c41ff7b46401de09",
                    "bff7a31dbdd301a034878db46401bc08",
                    "bff7a31dbdd30162e3c6e9b46401b609",
                    "bff7a31dbdd301638bd043b46401e507",
                    "dd03b560cab61000dfcf828e0ed60000",
                    "f4b2ef81c7aa0101e4178a401e070000",
                    "e9193e109ea20101e3f8bb15406e0000",
                    "bff7a31dbdd3010992dbcfb464016609",
                    "bff7a31dbdd3015fb7be0db56401240a",
                    "bff7a31dbdd301e528c686b46401a808",
                    "10cb36ecb7e91000df83c8ef05f00000"
                ]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Expedia",
        "platform": "workday",
        "api_url": "https://expedia.wd108.myworkdayjobs.com/wday/cxs/expedia/search/jobs",
        "company_slug": "search",
        "payload": {
            "appliedFacets": {
                "locations": [
                    "c553432013ba103bbc5bdba0c5f851e7",
                    "0210e11067580172e7b490ef4646e32e",
                    "c553432013ba103bbc58961dcd0a4df3",
                    "615d1a7dd801102dd0aa83af2e5ef473",
                    "c553432013ba103bbc5add671eaf5029",
                    "d4592151fa8e100bf6713848a881ae87",
                    "c553432013ba103bbc5c12b75a335250",
                    "c553432013ba103bbc58583e3cce4d80",
                    "c553432013ba103bbc5a737343d54f66",
                    "224ce31cd34310005ee2350cbe2d0000",
                    "c553432013ba103bbc581be7de044d12"
                ]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "DPR Construction",
        "platform": "workday",
        "api_url": "https://mydpr.wd5.myworkdayjobs.com/wday/cxs/mydpr/11212017/jobs",
        "company_slug": "11212017",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "T. Rowe Price",
        "platform": "workday",
        "api_url": "https://troweprice.wd5.myworkdayjobs.com/wday/cxs/troweprice/TRowePriceInternational/jobs",
        "company_slug": "TRowePriceInternational",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Disney",
        "platform": "workday",
        "api_url": "https://disney.wd5.myworkdayjobs.com/wday/cxs/disney/disneycareer/jobs",
        "company_slug": "disneycareer",
        "payload": {
            "appliedFacets": {
                "locations": [
                    "4f84d9e8a09701011a58839baa360000",
                    "4f84d9e8a09701011a6afaad40e30000",
                    "4f84d9e8a09701011a5b2c8df7e60000",
                    "4f84d9e8a09701011a6f6d34a6070000",
                    "4f84d9e8a09701011a595216d7b20000",
                    "4f84d9e8a09701011a7140a91d9e0000",
                    "4f84d9e8a09701011a69fd38359c0000",
                    "4f84d9e8a09701011a568ed1a62e0000",
                    "4f84d9e8a09701011a59d726dbab0000",
                    "4f84d9e8a09701011a5a5fd53da40000",
                    "4f84d9e8a09701011a6ff52600b00000",
                    "4f84d9e8a09701011a69c40e96710000",
                    "4f84d9e8a09701011a71d2e0e0e50000",
                    "4f84d9e8a09701011a72ab74b16d0000",
                    "4f84d9e8a09701011a5948763c4b0000",
                    "4f84d9e8a09701011a5a3cea04650000",
                    "4f84d9e8a09701011a6ded3d6b520000",
                    "4f84d9e8a09701011a574498fbfb0000",
                    "4f84d9e8a09701011a6f4c1aa3860000",
                    "4f84d9e8a09701011a75aec3e82c0000",
                    "4f84d9e8a09701011a5a6a0fddb20000",
                    "4f84d9e8a09701011a577e62d20b0000",
                    "4f84d9e8a09701011a740910665e0000",
                    "4f84d9e8a09701011a568bcec9810000",
                    "4f84d9e8a09701011a69f86739820000",
                    "4f84d9e8a09701011a66448e51f30000",
                    "4f84d9e8a09701011a5fa89789280000"
                ]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Cardlytics",
        "platform": "workday",
        "api_url": "https://cardlytics.wd5.myworkdayjobs.com/wday/cxs/cardlytics/CardlyticsExternalCareerSite/jobs",
        "company_slug": "CardlyticsExternalCareerSite",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Cadence",
        "platform": "workday",
        "api_url": "https://cadence.wd1.myworkdayjobs.com/wday/cxs/cadence/Univ_Careers/jobs",
        "company_slug": "Univ_Careers",
        "payload": {
            "appliedFacets": {
                "Location_Country": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Arrowstreet Capital",
        "platform": "workday",
        "api_url": "https://arrowstreetcapital.wd5.myworkdayjobs.com/wday/cxs/arrowstreetcapital/Arrowstreet/jobs",
        "company_slug": "Arrowstreet",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Applied Materials",
        "platform": "workday",
        "api_url": "https://amat.wd1.myworkdayjobs.com/wday/cxs/amat/external/jobs",
        "company_slug": "external",
        "payload": {
            "appliedFacets": {
                "Country": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Apex Fintech Solutions",
        "platform": "workday",
        "api_url": "https://peak6group.wd1.myworkdayjobs.com/wday/cxs/peak6group/apexfintechsolutions/jobs",
        "company_slug": "apexfintechsolutions",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "F5",
        "platform": "workday",
        "api_url": "https://ffive.wd5.myworkdayjobs.com/wday/cxs/ffive/f5jobs/jobs",
        "company_slug": "f5jobs",
        "payload": {
            "appliedFacets": {
                "locationCountry": ["bc33aa3152ec42d4995f4791a106ed09"],
                "workerSubType": ["7a119632acd0109fce74c72825633006"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "CrowdStrike",
        "platform": "workday",
        "api_url": "https://crowdstrike.wd5.myworkdayjobs.com/wday/cxs/crowdstrike/crowdstrikecareers/jobs",
        "company_slug": "crowdstrikecareers",
        "payload": {
            "appliedFacets": {
                "locationCountry": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "athenahealth",
        "platform": "workday",
        "api_url": "https://athenahealth.wd1.myworkdayjobs.com/wday/cxs/athenahealth/external/jobs",
        "company_slug": "external",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Nike",
        "platform": "workday",
        "api_url": "https://nike.wd1.myworkdayjobs.com/wday/cxs/nike/nke2/jobs",
        "company_slug": "nke2",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "PayPal",
        "platform": "workday",
        "api_url": "https://paypal.wd1.myworkdayjobs.com/wday/cxs/paypal/jobs/jobs",
        "company_slug": "jobs",
        "payload": {
            "appliedFacets": {
                "locations": [
                    "bcdc9518960a017aa0386da92d246c98",
                    "bcdc9518960a013d33bc4bac2d243c9a",
                    "bcdc9518960a0107cd73aaac2d247c9a",
                    "bcdc9518960a0144ab162eac2d24289a",
                    "bcdc9518960a01ed60c3fdab2d24089a",
                    "bcdc9518960a010e823762ab2d24a499",
                    "bcdc9518960a0133caf007aa2d24c498",
                    "bcdc9518960a01ccaa1510ac2d24149a",
                    "bcdc9518960a0193885068ab2d24a899",
                    "bcdc9518960a01ea70ec76ab2d24b099",
                    "bcdc9518960a01c3b2cdc1a92d249898",
                    "faedd7c80dd5102a3a26da00ac97fe39",
                    "972c653fa5d101110650babcf600e348",
                    "bcdc9518960a010a964775ac2d24589a",
                    "bcdc9518960a01bccca257ac2d24449a",
                    "bcdc9518960a01fd3226f8ab2d24049a",
                    "bcdc9518960a0188ea6cceab2d24e899"
                ]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Truist",
        "platform": "workday",
        "api_url": "https://truist.wd1.myworkdayjobs.com/wday/cxs/truist/Careers/jobs",
        "company_slug": "Careers",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Marvell",
        "platform": "workday",
        "api_url": "https://marvell.wd1.myworkdayjobs.com/wday/cxs/marvell/MarvellCareers/jobs",
        "company_slug": "MarvellCareers",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Jain Global",
        "platform": "workday",
        "api_url": "https://jainglobal.wd5.myworkdayjobs.com/wday/cxs/jainglobal/ExternalSite/jobs",
        "company_slug": "ExternalSite",
        "payload": {
            "appliedFacets": {
                "locations": [
                    "6c97ca11f7ab10021228bda0a8ac0000",
                    "9bb7dba022d010010a0530fb52460000"
                ]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Yahoo",
        "platform": "workday",
        "api_url": "https://ouryahoo.wd5.myworkdayjobs.com/wday/cxs/ouryahoo/careers/jobs",
        "company_slug": "careers",
        "payload": {
            "appliedFacets": {
                "locations": ["429c19fc6ff810015940b81d49a00000"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Snap",
        "platform": "workday",
        "api_url": "https://wd1.myworkdaysite.com/wday/cxs/snapchat/snap/jobs",
        "company_slug": "snap",
        "payload": {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "Samsung",
        "platform": "workday",
        "api_url": "https://sec.wd3.myworkdayjobs.com/wday/cxs/sec/Samsung_Careers/jobs",
        "company_slug": "Samsung_Careers",
        "payload": {
            "appliedFacets": {
                "Location_Country": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    {
        "name": "General Motors",
        "platform": "workday",
        "api_url": "https://generalmotors.wd5.myworkdayjobs.com/wday/cxs/generalmotors/careers_gm/jobs",
        "company_slug": "careers_gm",
        "payload": {
            "appliedFacets": {
                "Location_Country": ["bc33aa3152ec42d4995f4791a106ed09"]
            },
            "limit": 20,
            "offset": 0,
            "searchText": ""
        },
    },
    # ══════════════════════════════════════════════════════════════════════════════
    #  SMART RECRUITERS  — https://api.smartrecruiters.com/v1/companies/<company_id>/postings
    #  To add another company: copy a block, change name & company_slug.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Afficiency",
        "platform": "smartrecruiters",
        "api_url": "https://api.smartrecruiters.com/v1/companies/Afficiency/postings",
        "company_slug": "Afficiency",
    },
    {
        "name": "Axiado",
        "platform": "smartrecruiters",
        "api_url": "https://api.smartrecruiters.com/v1/companies/Axiado/postings",
        "company_slug": "Axiado",
    },
    {
        "name": "ServiceNow",
        "platform": "smartrecruiters",
        "api_url": "https://api.smartrecruiters.com/v1/companies/servicenow/postings",
        "company_slug": "servicenow",
    },
    {
        "name": "Solidigm",
        "platform": "smartrecruiters",
        "api_url": "https://api.smartrecruiters.com/v1/companies/Solidigm/postings",
        "company_slug": "Solidigm",
    },

    # ══════════════════════════════════════════════════════════════════════════════
    #  RIPPLING  — https://ats.rippling.com/<company_slug>/jobs
    #  To add another company: copy a block, change name & company_slug.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Bonsai Robotics",
        "platform": "rippling",
        "company_slug": "bonsairoboticsmain",
    },
    {
        "name": "Orna Therapeutics",
        "platform": "rippling",
        "company_slug": "orna-therapeutics",
    },
    {
        "name": "Resurety",
        "platform": "rippling",
        "company_slug": "resurety",
    },
    {
        "name": "AtmosZero",
        "platform": "rippling",
        "company_slug": "atmoszero-careers",
    },
    {
        "name": "Adapt",
        "platform": "rippling",
        "company_slug": "adapt",
    },
    {
        "name": "Galileo",
        "platform": "rippling",
        "company_slug": "galileo",
    },
    {
        "name": "Patronus AI",
        "platform": "rippling",
        "company_slug": "patronus-ai-jobs",
    },
    {
        "name": "SpreeAI",
        "platform": "rippling",
        "company_slug": "spreeai",
    },

    # ══════════════════════════════════════════════════════════════════════════════
    #  BAMBOOHR  — https://<tenant>.bamboohr.com/careers/list
    #  To add another company: copy a block, change name & company_slug.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Coherent",
        "platform": "bamboohr",
        "company_slug": "coherent",
    },
    
    {
        "name": "Berkshire Grey",
        "platform": "bamboohr",
        "company_slug": "berkshiregrey",
    },
    {
        "name": "Mujin",
        "platform": "bamboohr",
        "company_slug": "mujin",
    },
    {
        "name": "Hisense USA Corporation",
        "platform": "bamboohr",
        "company_slug": "hisenseusacorporation",
    },
    {
        "name": "Actfore",
        "platform": "bamboohr",
        "company_slug": "actfore",
    },

    # ══════════════════════════════════════════════════════════════════════════════
    #  ZOHO RECRUIT  — https://<tenant>.zohorecruit.in/jobs/Careers
    #  To add another company: copy a block, change name & company_slug.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Data Economy",
        "platform": "zohorecruit",
        "company_slug": "dataeconomy",
    },
    {
        "name": "Mobolutions",
        "platform": "zohorecruit",
        "company_slug": "mobolutions",
    },
    {
        "name": "Femto",
        "platform": "zohorecruit",
        "company_slug": "femto",
    },

    # ══════════════════════════════════════════════════════════════════════════════
    #  AMAZON  — https://www.amazon.jobs/en/search.json
    #  To add another company: copy a block, change name & company_slug.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Amazon",
        "platform": "amazon",
        "api_url": "https://www.amazon.jobs/en/search.json",
        "company_slug": "amazon",
        "payload": {
            "country[]": "USA",
            "country": "USA",
            "industry_experience[]": "less_than_1_year",
            "result_limit": 100
        },
    },

    # ══════════════════════════════════════════════════════════════════════════════
    #  ICIMS  — https://<subdomain>.icims.com/jobs/search
    #  To add another company: copy a block, change name & company_slug.
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Cotiviti",
        "platform": "icims",
        "company_slug": "cotiviti",
    },
    {
        "name": "Concord",
        "platform": "icims",
        "company_slug": "concord",
    },
    {
        "name": "Charles Schwab",
        "platform": "icims",
        "company_slug": "career-schwab",
    },
    # ══════════════════════════════════════════════════════════════════════════════
    #  TALENTBREW / RADANCY  — https://<site>/search-jobs/results
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Intuit",
        "platform": "talentbrew",
        "api_url": "https://jobs.intuit.com/search-jobs/results",
        "company_slug": "intuit",
        "payload": {
            "ActiveFacetID": "6252001",
            "RecordsPerPage": 100,
            "Distance": 50,
            "RadiusUnitType": 0,
            "ShowRadius": "False",
            "IsPagination": "False",
            "FacetFilters[0].ID": "6252001",
            "FacetFilters[0].FacetType": 2,
            "FacetFilters[0].Count": 1000,
            "FacetFilters[0].Display": "United States",
            "FacetFilters[0].IsApplied": "true",
            "SearchResultsModuleName": "Search Results",
            "SearchFiltersModuleName": "Search Filters",
            "SortCriteria": 0,
            "SortDirection": 0,
            "SearchType": 5,
            "ResultsType": 0,
        },
    },

    # ══════════════════════════════════════════════════════════════════════════════
    #  WORKABLE  — https://apply.workable.com/api/v3/accounts/<company_slug>/jobs
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Dyania Health",
        "platform": "workable",
        "company_slug": "dyania-health",
    },
    {
        "name": "Trexquant",
        "platform": "workable",
        "company_slug": "trexquant",
    },
    {
        "name": "Beyond 101",
        "platform": "workable",
        "company_slug": "beyond-101",
    },
    {
        "name": "Neo.Tax",
        "platform": "workable",
        "company_slug": "neo-tax",
    },
    {
        "name": "Teragonia",
        "platform": "workable",
        "company_slug": "teragonia",
    },
    {
        "name": "DataVisor",
        "platform": "workable",
        "company_slug": "datavisor-jobs",
    },

    # ══════════════════════════════════════════════════════════════════════════════
    #  MICROSOFT  — https://apply.careers.microsoft.com/api/pcsx/search
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "Microsoft",
        "platform": "microsoft",
        "company_slug": "microsoft",
        "payload": {
            "domain": "microsoft.com",
            "query": "",
            "location": "United States, Multiple Locations, Multiple Locations",
            "sort_by": "distance",
            "filter_include_remote": 1,
            "filter_seniority": "Entry",
        },
    },

    # ══════════════════════════════════════════════════════════════════════════════
    #  ORACLE CLOUD HCM  — Oracle Recruiting Cloud
    # ══════════════════════════════════════════════════════════════════════════════
    {
        "name": "JPMorgan Chase",
        "platform": "oraclecloud",
        "company_slug": "jpmc",
        "api_url": "https://jpmc.fa.oraclecloud.com/hcmRestApi/resources/latest/recruitingCEJobRequisitions",
        "payload": {
            "siteNumber": "CX_1001",
            "limit": 25,
            "sortBy": "POSTING_DATES_DESC",
            "selectedPostingDatesFacet": 30,
            "countryFilter": "US",
        },
    },
    {
        "name": "Goldman Sachs",
        "platform": "oraclecloud",
        "company_slug": "goldmansachs",
        "api_url": "https://hdpc.fa.us2.oraclecloud.com/hcmRestApi/resources/latest/recruitingCEJobRequisitions",
        "payload": {
            "siteNumber": "CX_3002",
            "limit": 10,
            "sortBy": "POSTING_DATES_DESC",
            "lastSelectedFacet": "LOCATIONS",
            "selectedLocationsFacet": "300000000229164",
            "countryFilter": "US",
        },
    },
    {
        "name": "Nokia",
        "platform": "oraclecloud",
        "company_slug": "nokia",
        "api_url": "https://fa-evmr-saasfaprod1.fa.ocs.oraclecloud.com/hcmRestApi/resources/latest/recruitingCEJobRequisitions",
        "payload": {
            "siteNumber": "CX_1",
            "limit": 25,
            "sortBy": "POSTING_DATES_DESC",
            "lastSelectedFacet": "LOCATIONS",
            "selectedLocationsFacet": "300000000480126",
            "selectedPostingDatesFacet": 30,
            "countryFilter": "",
        },
    },
    {
        "name": "Akamai",
        "platform": "oraclecloud",
        "company_slug": "akamai",
        "api_url": "https://fa-extu-saasfaprod1.fa.ocs.oraclecloud.com/hcmRestApi/resources/latest/recruitingCEJobRequisitions",
        "payload": {
            "siteNumber": "CX_1",
            "limit": 25,
            "sortBy": "POSTING_DATES_DESC",
            "locationId": "300000000469666",
            "countryFilter": "US",
        },
    },
]
