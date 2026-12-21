window.IQ_SCENARIO = {
  "meta": {
    "title": "One question, four IQs",
    "subtitle": "How an agent answers a single business question with the four capabilities of Microsoft IQ",
    "company": "Zava DIY",
    "persona": "Regional operations manager",
    "microsoftIq": "A unified intelligence layer for enterprise AI—one where every agent and Copilot interaction is grounded in a shared, continuously evolving understanding of the organization.",
    "syntheticNotice": "Illustrative - built from sample data, not live product output",
    "simulatedNotice": "Simulated: nothing was sent or changed"
  },
  "guard": {
    "domainTerms": [
      "zava", "diy", "hammer", "hammers", "claw", "seattle", "tacoma", "bellevue", "redmond",
      "spokane", "everett", "kirkland", "inventory", "stock", "supplier", "suppliers",
      "reorder", "sku", "retail", "retailer", "store", "stores", "contractor", "shelf"
    ]
  },
  "iqs": [
    {
      "id": "work",
      "name": "Work IQ",
      "color": "#0078D4",
      "icon": "m365-people",
      "asks": "How do people here work?",
      "definition": "Live understanding of how employees work, with context on people, collaboration, and workflows.",
      "provides": ["Mail", "Meetings", "Calendar", "Files", "Chats", "People"],
      "access": ["MCP", "A2A", "REST"],
      "notes": "Delegated user identity: Work IQ sees only what the signed-in user can access.",
      "focusNote": "Delegated user identity: Work IQ sees only what the signed-in user can access."
    },
    {
      "id": "fabric",
      "name": "Fabric IQ",
      "color": "#036C70",
      "icon": "fabric",
      "asks": "What is the live state of the business?",
      "definition": "The live state of the business, so agents understand business entities and their relationships, properties, actions, and rules.",
      "provides": ["OneLake data", "Power BI semantic models", "Ontology (preview)"],
      "access": ["MCP", "Data agents"],
      "notes": "An ontology defines entity types, properties and relationships in business language and binds them to data, here a lakehouse. It can also define rules, and operations agents add actions; this sample has neither.",
      "focusNote": "Ontology (preview): entity types, properties and relationships in business language, bound to lakehouse data. This sample defines no rules or actions."
    },
    {
      "id": "foundry",
      "name": "Foundry IQ",
      "color": "#5C2D91",
      "icon": "foundry-iq",
      "asks": "What do our policies and documents say?",
      "definition": "Curated institutional knowledge on the context of policies, authoritative documents, and reusable knowledge bases.",
      "provides": ["Knowledge bases", "Knowledge sources", "Agentic retrieval", "Citations"],
      "access": ["REST / SDK", "MCP"],
      "notes": "A knowledge base groups knowledge sources. Agentic retrieval plans sub-queries, runs them in parallel, reranks, and returns grounded results with citations. It is permission-aware: the end-user identity must be passed through.",
      "focusNote": "Permission-aware when set up: ACLs must be configured and the end-user identity passed through, so each user sees only the passages they are allowed to see."
    },
    {
      "id": "web",
      "name": "Web IQ",
      "color": "#A4262C",
      "icon": "web-globe",
      "asks": "What is happening in the world right now?",
      "definition": "Fresh, real-world intelligence from across the web.",
      "provides": ["Titles", "URLs", "Snippets", "Timestamps", "Provenance"],
      "access": ["REST", "MCP", "SDK"],
      "notes": "Web IQ returns ranked, citation-ready context. It does not write the final answer - the agent does.",
      "focusNote": "Web IQ returns ranked, citation-ready context (titles, URLs, snippets, timestamps, provenance). It does not write the final answer - the agent does. Live results vary."
    }
  ],
  "question": "Seattle reports the Professional Claw Hammer is out of stock. What are colleagues asking for, which stores can cover it, and who must approve an emergency reorder?",
  "plan": [
    { "iq": "work", "subquestion": "What are colleagues saying about the Professional Claw Hammer, and what have they asked for?" },
    { "iq": "fabric", "subquestion": "How many does Seattle really have, and which stores can cover it?" },
    { "iq": "foundry", "subquestion": "Which roles are responsible for inventory strategy and budget oversight?" },
    { "iq": "web", "subquestion": "Is there current news about hammer recalls or hand-tool supply delays?" }
  ],
  "evidence": {
    "work": [
      {
        "id": "W1", "kind": "mail", "icon": "m365-mail",
        "title": "Urgent: hammer out of stock at Seattle",
        "snippet": "Shelf empty for three days, at least six complaints this week. Asks for a stock check and a transfer, or an emergency reorder if other stores are low.",
        "meta": "Mail - Marcus Chen, Regional Operations Manager",
        "cite": "[W1]"
      },
      {
        "id": "W2", "kind": "mail", "icon": "m365-mail",
        "title": "Weekly inventory report flags Seattle",
        "snippet": "Zero stock on several hand tools. Bellevue and Redmond seem to have units; asks to verify the numbers, arrange a transfer and check Tacoma or Online for surplus.",
        "meta": "Mail - Priya Sharma, Inventory Analyst",
        "cite": "[W2]"
      },
      {
        "id": "W3", "kind": "mail", "icon": "m365-mail",
        "title": "Third escalation on the same hammer",
        "snippet": "A contractor needs five units for a job this weekend and wants them by Friday.",
        "meta": "Mail - Jordan Lee, Customer Support Lead",
        "cite": "[W3]"
      }
    ],
    "fabric": {
      "graph": {
        "label": "Ontology (preview)",
        "nodes": [
          { "id": "store", "label": "Store", "x": 58, "y": 44 },
          { "id": "inventory", "label": "Inventory", "x": 208, "y": 44, "value": "30 left" },
          { "id": "category", "label": "Category", "x": 58, "y": 134 },
          { "id": "product", "label": "Product", "x": 208, "y": 134 },
          { "id": "supplier", "label": "Supplier", "x": 358, "y": 134, "value": "3-12 days" }
        ],
        "edges": [
          { "from": "store", "to": "inventory", "label": "holds" },
          { "from": "inventory", "to": "product", "label": "records stock for" },
          { "from": "category", "to": "product", "label": "contains" },
          { "from": "supplier", "to": "product", "label": "supplies" }
        ]
      },
      "rule": {
        "id": "R1",
        "title": "How the agent reads the data",
        "text": "Stock is low when available quantity (on hand minus reserved) is at or below the reorder point.",
        "meta": "Applied by the agent. This sample defines no rules.",
        "cite": "[R1]"
      },
      "facts": [
        {
          "id": "F1", "kind": "fact", "icon": "fabric-graph",
          "title": "Seattle has 30 available, not zero",
          "snippet": "41 on hand minus 11 reserved leaves 30, exactly its reorder point of 30. The reorder quantity is 50.",
          "meta": "Ontology: Store, Inventory, Product",
          "cite": "[F1]"
        },
        {
          "id": "F2", "kind": "fact", "icon": "fabric-lakehouse",
          "title": "Bellevue and Redmond do not stock it",
          "snippet": "Neither does Kirkland. Available elsewhere: Tacoma 106, Online 78, Everett 72, Spokane 48.",
          "meta": "Ontology: Store, Inventory",
          "cite": "[F2]"
        },
        {
          "id": "F3", "kind": "fact", "icon": "fabric-graph",
          "title": "Two suppliers: 12 days or 3",
          "snippet": "Olympic Outdoor Goods (primary): 12-day lead time, $13.16 a unit. Harbor Home Products: 3 days, $20.16.",
          "meta": "Ontology: Supplier, Product",
          "cite": "[F3]"
        }
      ],
      "action": {
        "id": "A1",
        "label": "Move stock or reorder",
        "note": "Proposed by the agent - needs approval",
        "gated": true
      }
    },
    "foundry": [
      {
        "id": "K1", "kind": "document", "icon": "file",
        "title": "Chief Operating Officer role",
        "snippet": "Develops and implements strategy for inventory and stock levels, and manages the company's budget and financial operations.",
        "meta": "Role library (sample HR document)",
        "cite": "[K1]"
      },
      {
        "id": "K2", "kind": "document", "icon": "file",
        "title": "Senior Manager of Operations role",
        "snippet": "Oversees supply chain, production, customer service, logistics and finance.",
        "meta": "Role library (sample HR document)",
        "cite": "[K2]"
      }
    ],
    "web": [
      {
        "id": "N1", "kind": "news", "icon": "web-globe",
        "title": "Hand-tool lead times stretch at large makers",
        "snippet": "Two large makers now quote longer lead times on forged steel heads, so reorders may arrive later than usual.",
        "meta": "Illustrative - Trade Hardware Weekly (fictional) - published 3 hours ago",
        "cite": "[N1]"
      },
      {
        "id": "N2", "kind": "news", "icon": "alerts",
        "title": "No open recall notice for 16 oz claw hammers",
        "snippet": "The safety board's recall list shows no open notices for this product type this month.",
        "meta": "Illustrative - Consumer Safety Board (fictional) - published 45 minutes ago",
        "cite": "[N2]"
      }
    ]
  },
  "answer": {
    "summary": "The emails say Seattle is empty, but the data shows 30 hammers available, exactly at its reorder point. Tacoma, Online and Everett can cover a transfer.",
    "points": [
      {
        "text": "Seattle is not at zero: 30 available, exactly at its reorder point of 30. Check the shelf as well as reordering.",
        "cites": ["F1", "R1", "W1"]
      },
      {
        "text": "Bellevue and Redmond do not stock this hammer. Tacoma (106), Online (78) and Everett (72) do.",
        "cites": ["F2", "W2"]
      },
      {
        "text": "A reorder takes 12 days from the primary supplier, 3 from the secondary.",
        "cites": ["F3"]
      },
      {
        "text": "Inventory strategy and budget sit with the Chief Operating Officer; the Senior Manager of Operations oversees supply chain and logistics.",
        "cites": ["K1", "K2"]
      },
      {
        "text": "Check recall and supply news before moving stock (illustrative).",
        "cites": ["N1", "N2"]
      }
    ],
    "actions": [
      {
        "label": "Transfer 50 hammers from Tacoma to Seattle",
        "gated": true,
        "cites": ["F2"]
      },
      {
        "label": "Hold 5 units for the contractor by Friday",
        "gated": true,
        "cites": ["W3"]
      },
      {
        "label": "Ask the Chief Operating Officer to approve an emergency reorder with the 3-day supplier",
        "gated": true,
        "cites": ["F3", "K1"]
      }
    ],
    "approvalNote": "Every action waits for a human decision."
  },
  "composition": {
    "statusNote": "Status varies by surface - see docs/10-working-together.md. Fabric ontology and the Work IQ and Fabric knowledge sources are preview.",
    "identityNote": "The user's identity should travel with the request. Each IQ trims differently: Work IQ is user-scoped, Fabric data agents run as the requesting user, and Foundry IQ needs configured ACLs plus the user token.",
    "patterns": [
      {
        "id": "A",
        "title": "Pattern A - the agent fans out",
        "summary": "The agent calls each IQ through its own endpoint, then synthesizes one answer.",
        "agentNote": "Synthesizes one cited answer",
        "steps": [
          "The agent receives the question with the user's identity",
          "It calls Work IQ, Fabric IQ, Foundry IQ and Web IQ, each on its own endpoint",
          "It combines the evidence and writes one cited answer"
        ],
        "targets": [
          { "iq": "work", "protocols": ["MCP", "A2A", "REST"] },
          { "iq": "fabric", "protocols": ["MCP", "Data agent"], "preview": true },
          { "iq": "foundry", "protocols": ["REST / SDK", "MCP"] },
          { "iq": "web", "protocols": ["REST", "MCP", "SDK"] }
        ]
      },
      {
        "id": "B",
        "title": "Pattern B - one knowledge base",
        "summary": "The agent calls one Foundry IQ knowledge base. Agentic retrieval queries indexed content and remote sources, and returns cited results.",
        "agentNote": "Writes the answer from cited results",
        "steps": [
          "The agent receives the question with the user's identity",
          "It calls one Foundry IQ knowledge base",
          "Agentic retrieval plans sub-queries, runs them in parallel, reranks, and returns cited results"
        ],
        "hub": {
          "label": "Foundry IQ knowledge base",
          "detail": "Agentic retrieval across its knowledge sources",
          "stages": ["Plan sub-queries", "Run them in parallel", "Rerank", "Return cited results"],
          "iq": "foundry",
          "protocols": ["REST / SDK", "MCP"]
        },
        "sourcesLabel": "Indexed content plus remote knowledge sources",
        "sources": [
          { "iq": "foundry", "label": "Indexed content" },
          { "iq": "fabric", "label": "Fabric ontology / data agent", "preview": true },
          { "iq": "work", "label": "Work IQ", "preview": true },
          { "iq": "web", "label": "Web" }
        ]
      }
    ]
  },
  "takeaways": [
    { "iq": "work", "text": "Work IQ brings what colleagues are asking for and who to loop in - only what the signed-in user can see." },
    { "iq": "fabric", "text": "Fabric IQ brings where the stock really is: Seattle is not at zero, and the two stores the emails point to do not stock the item." },
    { "iq": "foundry", "text": "Foundry IQ brings who owns the decision, as cited passages from company documents, trimmed to the user's permissions when ACLs and the user token are in place." },
    { "iq": "web", "text": "Web IQ brings fresh outside context as ranked, citation-ready results. The agent still writes the answer." }
  ],
  "links": [
    { "label": "Microsoft IQ overview", "href": "https://learn.microsoft.com/en-us/microsoft-iq/", "note": "The unified intelligence layer for enterprise AI" },
    { "label": "Fabric IQ overview", "href": "https://learn.microsoft.com/en-us/fabric/iq/overview", "note": "Entities, relationships, properties and rules" },
    { "label": "What is Foundry IQ", "href": "https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq", "note": "Knowledge bases and agentic retrieval" },
    { "label": "Work IQ", "href": "https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq", "note": "People, collaboration and workflows" },
    { "label": "Web IQ", "href": "https://learn.microsoft.com/en-us/web-iq/", "note": "Fresh, citation-ready web context" }
  ],
  "steps": [
    {
      "id": "intro", "title": "Meet the four IQs", "view": "intro",
      "caption": "Microsoft IQ is one intelligence layer with four complementary capabilities.",
      "notes": "Set the frame: one business question, four kinds of context. The story is illustrative, built from Microsoft's public sample data about a fictional retailer; it is not live product output. Press Next to see the question."
    },
    {
      "id": "ask", "title": "A business question arrives", "view": "ask",
      "caption": "The user asks in plain language. Their identity travels with the request.",
      "notes": "Read the question aloud. Point out that the four lanes are idle: nothing has been fetched yet."
    },
    {
      "id": "plan", "title": "The agent plans", "view": "plan",
      "caption": "The agent splits the question into one sub-question per IQ.",
      "notes": "Each sub-question matches what that IQ is good at. Work IQ: what colleagues are saying. Fabric IQ: where the stock really is. Foundry IQ: who owns the decision. Web IQ: the outside world."
    },
    {
      "id": "work", "title": "Work IQ: how people work", "view": "lane", "iq": "work",
      "caption": "Three emails from colleagues, limited to what the signed-in user can access.",
      "notes": "Highlight the delegated identity: the agent only sees what this user could open themselves. Live equivalent: the three seeded emails in a test mailbox. They say Seattle is empty and that Bellevue and Redmond seem to have units. Hold that thought for the next lane."
    },
    {
      "id": "fabric", "title": "Fabric IQ: the live state of the business", "view": "lane", "iq": "fabric",
      "caption": "An ontology links entities to lakehouse data. The agent reads the numbers; this sample ontology defines no rules or actions.",
      "notes": "Walk the graph: a store holds inventory, inventory records stock for a product, a supplier supplies it and a category contains it. The ontology is in preview. Contrast with the emails: Seattle is not at zero, and Bellevue and Redmond do not stock the item. The reading of the data is the agent's, and a person approves anything that moves stock."
    },
    {
      "id": "foundry", "title": "Foundry IQ: documents with citations", "view": "lane", "iq": "foundry",
      "caption": "Agentic retrieval returns grounded passages with citations, trimmed to the user's permissions when ACLs and the user token are in place.",
      "notes": "Source: the role library, a sample HR document. Each passage carries a citation chip. The documents name the roles that own inventory strategy and budget; they do not contain an approval policy. The end-user identity must be passed through for permission trimming."
    },
    {
      "id": "web", "title": "Web IQ: fresh outside context", "view": "lane", "iq": "web",
      "caption": "Illustrative result: live Web IQ results vary. Ranked, citation-ready results with timestamps and provenance; Web IQ does not write the answer.",
      "notes": "There is no sample data for Web IQ: any current question works live. The publishers here are fictional and the results are illustrative. Note the timestamps: freshness is the point."
    },
    {
      "id": "answer", "title": "One grounded answer", "view": "answer",
      "caption": "Every point cites its evidence. Every action waits for a human decision.",
      "notes": "Click Approve, Edit or Decline to show the simulation. Nothing is sent or changed. The emails said Seattle was empty; the data says 30 are available, so the answer asks for a shelf check as well as a reorder. Tacoma keeps 56 after the transfer, above its reorder point of 25."
    },
    {
      "id": "under-the-hood", "title": "Under the hood: two composition patterns", "view": "composition",
      "caption": "Fan out to each IQ, or ask one Foundry IQ knowledge base that reaches the others.",
      "notes": "Both patterns are documented. Be explicit that status varies by surface and that several sources are preview."
    },
    {
      "id": "takeaways", "title": "Takeaways", "view": "takeaways",
      "caption": "One question, four kinds of context, one answer a human can approve.",
      "notes": "Close with one takeaway per IQ and point to the public documentation and to the IQ Deep Dive repository, which holds the sample data behind this story."
    }
  ]
};
