# n8n Workflow Portfolio

[![validate](https://github.com/Redsf/n8n-workflows/actions/workflows/validate.yml/badge.svg)](https://github.com/Redsf/n8n-workflows/actions/workflows/validate.yml)

![Six workflows from this repo as real n8n canvases: abandoned cart recovery, cold email outreach, invoice processing, applicant screening, order and fulfillment sync, and review management, each labelled with its production outcome](assets/portfolio-hero.png)

A collection of 115 production-style n8n automations covering AI agents, RAG knowledge systems, e-commerce operations, real estate, and HR document processing. Each workflow lives in its own folder as a ready-to-import JSON file with a README explaining what it does, how it's wired, and how to configure it.

> 🔎 **[Browse all 115 in the searchable gallery →](https://redsf.github.io/n8n-workflows/)** Search by app or task, then copy any workflow and paste it straight into n8n.

These solve real operational problems: recovering abandoned carts, qualifying and routing leads, extracting data from invoices, answering questions with grounded AI, and keeping teams informed without manual busywork.

> **By [Redowan Ahmed Farhan](https://github.com/Redsf)** — AI Automation Engineer. Several of these workflows are the credential-free reference builds of systems I've shipped to production for clients. The numbers below are results from those live deployments.
>
> 🏅 **Official n8n creator** — selected workflows from this portfolio are published on n8n's template marketplace: [n8n.io/creators/redowanfarhan →](https://n8n.io/creators/redowanfarhan/)

## Real-world impact

| Workflow in this repo | Where it ran | Outcome |
|---|---|---|
| [Abandoned Cart Recovery Engine](abandoned_cart_recovery_engine) | Shopify store | **14%** of abandoned carts recovered · **+9%** monthly revenue |
| [Order & Fulfillment Sync](order_fulfillment_sync_automation) | E-commerce ops | **1,500+ orders/mo** on autopilot · **−95%** entry errors · 3 hrs/day saved |
| [AI Review & Reputation Manager](ai_review_reputation_manager) | Local business | **100%** review coverage · rating climbed **4.2 → 4.7★** in 6 months |
| [Automated Invoice Processing](automated_invoice_document_processing) | Finance team | Month-end close from **3 days → near zero** |
| [Cold Email Outreach Automation](cold_email_outreach_automation) | B2B SaaS | **−87%** manual work · **10–12 meetings/mo** booked |
| [AI Applicant Screening (CV pipeline)](cv_processing_workflow) | HR / recruiting | **200+ CVs/opening** · **−80%** screening time |
| [Automated Client Ad Reporting](automated_client_ad_reporting) | Agency ops | **12 hrs/mo saved per client** · 100% reports on time |

## Architecture diagrams

Five of the flagship workflows above are broken down node-by-node with Mermaid flowcharts —
no images needed, renders directly on GitHub: **[ARCHITECTURE.md →](ARCHITECTURE.md)**

## How to use a workflow

1. Open the folder for the workflow you want.
2. Read its `README.md` for what it does, the trigger, and the setup steps.
3. In n8n, go to **Workflows → Import from File** and select the `.json` file.
4. Connect the credentials listed in the workflow's README, then activate it.

Credentials are referenced by name only. No API keys, tokens, or secrets are stored in any of these files, and every credential ID is the `REPLACE_WITH_CREDENTIAL_ID` placeholder rather than an ID from a real n8n instance.

## Quality checks

Every push runs [`scripts/validate_workflows.py`](scripts/validate_workflows.py)
across all 115 workflows, plus a gitleaks scan of the working tree.

**Blocking (fails the build):**

- Invalid JSON, or a file that isn't an n8n export
- A live API key pattern anywhere in the file
- A credential ID that isn't the public placeholder — these leak which credential a private instance used and break import for everyone else

**Advisory (reported, doesn't block):**

- No Error Trigger and no shared error workflow — failures pass unnoticed
- Nodes not connected to anything
- Disabled nodes left on the canvas

The advisory checks are deliberately not blocking, because they describe
reliability posture rather than correctness. Worth knowing: **99 of 115
workflows have error handling**, either their own Error Trigger or the shared
[Workflow Error Handler](workflow_error_handler). The rest will fail silently
if you activate them as-is. The validator tells you which ones on every run.

Run it locally before opening a PR:

```bash
python scripts/validate_workflows.py .
```

Add `--strict` to treat the advisory warnings as failures.

## Workflows

### AI Agents & RAG Knowledge Systems

| # | Workflow | Summary |
|---|----------|---------|
| 01 | [Multilingual AI Hotel Guest Assistant](multilingual_guest_assistant) | WhatsApp/Viber guest support agent that answers in the guest's language, grounded in a hotel knowledge base, with front-desk escalation. |
| 02 | [Finance Docs Q&A in Slack](finance_docs_qa_slack) | Indexes emailed invoices and statements in Qdrant and answers /finance questions in Slack, including what is overdue. |
| 03 | [Company Website Enricher](company_website_enricher) | Reads each new company's website (homepage plus about/contact pages), saves a Claude-written profile with social links and contact email to Google Sheets. |
| 04 | [HR Policy Assistant (BambooHR)](hr_policy_assistant_bamboohr) | Chat assistant that answers policy and benefits questions from the handbook, finds forms in BambooHR and hands personal matters to HR on Slack. |
| 05 | [RAG-Powered Internal Knowledge Chatbot](rag_internal_knowledge_chatbot) | Nightly sync from Notion and Google Drive into Pinecone, with a Slack-triggered Q&A agent. |
| 06 | [Telegram IT & HR Helpdesk (Voice Notes)](telegram_helpdesk_voice) | Telegram helpdesk that transcribes voice notes, answers from the IT/HR handbook and logs tickets in Google Sheets. |
| 07 | [Customer Service Agent with RAG](customer_service_agent_rag) | Reads incoming support emails and drafts grounded replies from a Supabase vector store. |
| 08 | [RAG Model with Supabase & Postgres](rag_model_supabase_postgres) | Adds Telegram as a second interface and Postgres-backed chat memory on top of a Supabase RAG pipeline. |
| 09 | [Supabase Docs Chat Agent](supabase_docs_chat_agent) | Auto-indexes files uploaded to Supabase Storage into pgvector; a team chat agent answers from them and names its sources. |
| 10 | [Zoom Meeting Follow-up to ClickUp](zoom_meeting_followup_clickup) | Turns a finished Zoom transcript into minutes, decisions and ClickUp tasks for every action someone took on, with a Slack recap. |
| 11 | [Website Chat Assistant with Lead Capture](website_chat_assistant_lead_capture) | Brand-voice website chat that answers only from your company-guide Google Doc and turns quote or booking requests into leads in Sheets and Slack. |
| 12 | [PDF Q&A with Page Citations](pdf_qa_page_citations) | Indexes PDFs from a Drive folder page by page in Pinecone and answers questions with numbered page citations and a source list. |
| 13 | [Earnings Report Analyst](earnings_report_analyst) | Turns an earnings report PDF into a one-page briefing with figures exactly as reported, saved to Google Docs and emailed. Not investment advice. |

### Customer Communication & Support

| # | Workflow | Summary |
|---|----------|---------|
| 14 | [WhatsApp AI Sales Agent](whatsapp_ai_sales_agent) | Pinecone-grounded sales agent on WhatsApp with calendar booking and conversation memory. |
| 15 | [Cold Email Outreach Automation](cold_email_outreach_automation) | Batches prospects from a sheet, personalizes outreach with an LLM, and sends with rate limiting. |
| 16 | [Gmail AI Auto-Reply Agent](gmail_ai_auto_reply_agent) | Watches a Gmail inbox and drafts context-aware replies automatically. |
| 17 | [Gmail Customer Support Agent](gmail_customer_support_agent) | Triages and answers customer support emails with an LLM agent and conversation memory. |
| 18 | [Email Department Router](email_department_router) | Sorts a shared inbox: forwards each email to the right team with a summary, archives spam, and flags urgent ones on Slack. |
| 19 | [WhatsApp After-Hours Responder](whatsapp_after_hours_responder) | Passes WhatsApp messages to staff on Slack during opening hours; after hours, Claude answers from an FAQ sheet and leaves a morning note. |
| 20 | [Sales Meeting Prep Brief](sales_meeting_prep_brief) | Each weekday morning, sends a WhatsApp prep brief for every external meeting using the calendar, HubSpot and the company website. |
| 21 | [Zendesk Ticket Triage](zendesk_ticket_triage) | Categorises, prioritises and mood-tags new Zendesk tickets, adds a draft reply as a private note, and escalates urgent or angry ones. |
| 22 | [Inbox Triage with Slack Approval](inbox_triage_slack_approval) | Claude summarises each real email and drafts a reply; nothing is sent until you approve it in Slack. Newsletters are filtered out first. |
| 23 | [Outlook Action Items to monday.com](outlook_action_items_monday) | Finds the tasks you personally need to do in new Outlook email and creates monday.com items with due dates. |
| 24 | [WhatsApp Knowledge Base Bot](whatsapp_knowledge_base_bot) | Learns every document dropped in a Drive folder (Qdrant) and answers WhatsApp customers only from those documents. |
| 25 | [Restaurant Voice Agent Tools](restaurant_voice_agent_tools) | Webhook tools for a restaurant phone agent: menu answers from Sheets, capacity checks and bookings in Google Calendar. |

### E-commerce & Operations

| # | Workflow | Summary |
|---|----------|---------|
| 26 | [Vision AI Receipt & Document Verification](vision_receipt_verification) | Validates receipt/invoice images against expected booking values with AI vision and routes exceptions for review. |
| 27 | [Abandoned Cart Recovery Engine](abandoned_cart_recovery_engine) | Shopify checkout-abandonment recovery sequence with timed follow-ups across email and WhatsApp. |
| 28 | [Order & Fulfillment Sync Automation](order_fulfillment_sync_automation) | Syncs new Shopify orders to a database and polls delivery status, notifying customers and staff. |
| 29 | [Ecommerce Order Notifier & Logger](ecommerce_order_notifier_logger) | Webhook-driven order intake that logs to Google Sheets and alerts the team on Slack. |
| 30 | [Daily Product Pricing Monitor](daily_product_pricing_monitor) | Scheduled competitor price checks with Slack/email alerts when prices move outside range. |
| 31 | [Real-Time Inventory & Auto-Reorder Pipeline](realtime_inventory_auto_reorder_pipeline) | Monitors stock levels and uses an AI agent to decide and trigger reorders before stockouts. |
| 32 | [WooCommerce Order Support Agent](woocommerce_order_support_agent) | Answers order questions from real WooCommerce data only after verifying the customer email; refunds and complaints go to a person on Slack. |
| 33 | [WooCommerce Product Finder Chat](woocommerce_product_finder_chat) | Personal-shopper chat that searches live in-stock WooCommerce products and recommends up to three with price, reason and link. |

### Real Estate & Appointment Scheduling

| # | Workflow | Summary |
|---|----------|---------|
| 34 | [Appointment Reminder Sender](appointment_reminder_sender) | Daily scheduled reminders pulled from a bookings sheet, sent by email with a Slack digest. |

### Marketing, Content & Growth

| # | Workflow | Summary |
|---|----------|---------|
| 35 | [Negative Review Monitor](negative_review_monitor) | Polls review sources on a schedule and alerts the team the moment a negative review appears. |
| 36 | [AI Review & Reputation Manager](ai_review_reputation_manager) | LLM-drafted responses to incoming reviews, batched hourly with Slack approval routing. |
| 37 | [Automated Client Ad Reporting](automated_client_ad_reporting) | Weekly ad-performance pull, summarized by an LLM, and emailed to clients automatically. |
| 38 | [HN Who's Hiring Matcher](hn_hiring_matcher) | Monthly: finds the new HN Who is hiring thread, scores each post against your profile with Claude, saves strong matches and emails a digest. |
| 39 | [AI Content Repurposing & Social Publishing](ai_content_repurposing_social_publishing) | Turns one submitted piece of content into multiple platform-ready posts and tracks weekly performance. |
| 40 | [SEO & Competitor Intelligence Pipeline](seo_competitor_intelligence_pipeline) | Weekly SEO and competitor data pull, summarized by an LLM and delivered by email. |
| 41 | [AI LinkedIn Content Machine](ai_linkedin_content_machine) | Sources trending topics via Apify/SerpAPI and drafts and publishes LinkedIn posts with AI. |
| 42 | [AI Newsletter Generator (RSS → Email)](ai_newsletter_generator_rss_to_email) | Aggregates RSS feeds, curates and writes a newsletter draft, and emails it out. |
| 43 | [Comment Responder for LinkedIn](linkedin_comment_responder) | Scheduled scan of LinkedIn post comments with AI-drafted replies logged for review. |
| 44 | [LinkedIn Post Scraper](linkedin_post_scraper) | Form-triggered LinkedIn scraping and AI analysis pipeline with results written to Google Sheets. |
| 45 | [Instagram Content Planner](instagram_content_planner) | Every Monday, reads your niche's trend feeds and has Claude plan the week's Instagram posts as drafts in a content calendar for the team to approve. |
| 46 | [FAQ Answer Writer](faq_answer_writer) | Answers unanswered FAQ rows from your knowledge doc only, quotes its source, and marks weak answers for review. |
| 47 | [Topic Digest Subscriptions](topic_digest_subscriptions) | Sign-up form, token unsubscribe and a 7am RSS digest written by Claude once per topic and emailed to each reader. |
| 48 | [Blog Post to Social Posts](blog_to_social_posts) | Turns each new blog post into a LinkedIn and an X post with Claude, published after one-tap Slack approval. |

### HR & Document Automation

| # | Workflow | Summary |
|---|----------|---------|
| 49 | [Automated Invoice & Document Processing Pipeline](automated_invoice_document_processing) | Extracts structured data from emailed invoices with an LLM and writes it to a database. |
| 50 | [AI Document & Invoice Extraction (Google Drive)](ai_document_invoice_extraction_google_drive) | Watches a Google Drive folder and extracts invoice data with GPT into Google Sheets. |
| 51 | [AI Employee Onboarding Automation](employee_onboarding_automation) | Form-triggered onboarding that generates welcome content, provisions access requests, and notifies HR/IT/manager. |
| 52 | [Job Application CV Processing Workflow](cv_processing_workflow) | Parses submitted CVs with an LLM, scores candidates, and logs structured results. |
| 53 | [Study Pack Generator (Google Drive)](study_pack_generator_drive) | Drop a PDF in Drive and get a Google Doc with section notes, key terms and an 8-question self-test. |
| 54 | [AI Screening Interview (Chat)](ai_screening_interview_chat) | Chat interview that asks each role's questions from a Google Sheet one at a time and saves neutral scores and a summary. |
| 55 | [RFP Response Drafter](rfp_response_drafter) | Lists every question in an RFP, drafts answers from your capability library, flags gaps, and writes the first draft into Google Docs. |
| 56 | [Invoice Extraction with Human-in-the-Loop (Cradl AI)](invoice_extraction_human_in_loop_cradl) | Extracts invoice data via Cradl AI, routes low-confidence fields to a human reviewer, and auto-trains the model from corrections. |
| 57 | [Airtable Rule-Driven Document Extractor](airtable_rule_driven_extractor) | Extracts fields from PDFs in Airtable; what to extract lives in a Field Rules table, and missing values are flagged for review. |
| 58 | [Resume Parser to Google Sheets](resume_parser_sheets) | Hosted upload form that turns PDF resumes into clean candidate rows in Google Sheets and tells the recruiter. |
| 59 | [ERPNext Applicant Screener](erpnext_applicant_screener) | Scores each new ERPNext applicant's resume against the job opening, saves the score back, and shortlists by a plain rule. Never auto-rejects. |

### Lead Generation & Sales

Built for small and mid-size US service firms (accounting, wealth management, insurance, real estate, professional services). Errors go to the shared Workflow Error Handler, with human approval before anything client-facing goes out where it matters, and a log sheet.

| # | Workflow | Summary |
|---|----------|---------|
| 60 | [Speed-to-Lead Instant Response](speed_to_lead_instant_response) | Texts and emails every new lead a booking link within seconds, alerts the rep, and escalates with a HubSpot task if nobody has made contact after 15 minutes. |
| 61 | [Missed-Call Text Back](missed_call_text_back) | Texts missed Twilio callers a booking link (open-hours vs after-hours wording), creates HubSpot callback tasks and alerts the team. |
| 62 | [AI Receptionist (Website Chat)](ai_receptionist_website_chat) | Website chat agent that answers from a business profile, saves leads to HubSpot, checks Google Calendar and books meetings, with Slack handoff. |
| 63 | [Old Lead Revival](old_lead_revival) | Finds HubSpot leads cold for 90+ days, drafts personal check-ins with AI, and sends only after Slack approval. |
| 64 | [Proposal Generator (HubSpot + Google Docs)](proposal_generator_hubspot_docs) | Builds a proposal from deal line items in a Google Docs template, gets Slack approval, emails the PDF, and moves the deal stage. |
| 65 | [Stale Deal Reminder](stale_deal_reminder) | Daily per-rep Slack digests of idle HubSpot deals with AI next steps, one-time follow-up tasks, and a manager alert at 14+ days. |
| 66 | [Referral Tracking & Rewards](referral_tracking_rewards) | Logs referrals, thanks referrers, and announces each new referral in Slack. |
| 67 | [Workflow Error Handler](workflow_error_handler) | Shared error workflow for the lead & sales set: posts any failed run to Slack and logs it to an error sheet. |
| 68 | [Missed-Call Reply Classifier](missed_call_reply_classifier) | Sorts texts sent back after a missed-call text with AI (urgent, booking, question, opt-out) and posts them to Slack. |
| 69 | [Lead Revival Reply Alert](lead_revival_reply_alert) | Watches Gmail for replies to revival emails and alerts the rep in Slack. |
| 70 | [Referral Reward on Deal Won](referral_reward_on_deal_won) | On closed-won, asks finance to send the referral reward, emails the referrer and marks the reward sent exactly once. |

### Business Operations

Money, onboarding, reviews and industry workflows for the same kind of firms: accounting and CPA, insurance, real estate and home services. Errors go to the shared [Workflow Error Handler](workflow_error_handler).

| # | Workflow | Summary |
|---|----------|---------|
| 71 | [Unpaid Invoice Chaser](unpaid_invoice_chaser) | Chases overdue QuickBooks invoices with friendly, firm and final reminders, alerts the owner on final notices, and logs every reminder. |
| 72 | [Review Request After a Job](review_request_after_job) | Asks for a rating after each job; happy customers get the Google review link, unhappy ones go to the owner with a HubSpot recovery task. |
| 73 | [AI Lead Intake & Scoring](ai_lead_intake_scoring) | Scores website leads 0-100 with Claude against your ideal client, saves them to HubSpot, and routes hot, warm and cold leads differently. |
| 74 | [Client Onboarding Kickoff](client_onboarding_kickoff) | On signing, creates the client folder and document checklist, sends a welcome email with upload and kickoff links, and briefs the team. |
| 75 | [Client Document Upload Check](client_document_upload_check) | Hosted upload form that files each document to Drive, has Claude match it to the checklist, and emails the client what is still needed. |
| 76 | [Missing Document Chaser](missing_document_chaser) | Daily tax-season reminders for missing client documents with a deadline countdown, escalating to the preparer after three ignored emails. |
| 77 | [IRS & State Notice Triage](irs_state_notice_triage) | Claude reads forwarded IRS or state notice PDFs, extracts the deadline and amount, creates a HubSpot task, and flags urgent notices. |
| 78 | [Policy Renewal Chaser](policy_renewal_chaser) | Contacts insurance clients 60, 30 and 7 days before renewal by email, task and text, sending each notice only once. |
| 79 | [Estimate Request to AI Quote](estimate_request_ai_quote) | Claude prices estimate requests from your price book into a Google Docs quote, owner approves in Slack, PDF is emailed and a deal is created. |
| 80 | [Real Estate Deal Deadline Tracker](real_estate_deal_deadline_tracker) | Daily scan of contract deadlines (inspection, appraisal, financing, closing) with agent reminders, overdue alerts and a team board. |
| 81 | [Weekly Owner KPI Report](weekly_owner_kpi_report) | Monday report of invoiced, collected, overdue, new leads and deals won from QuickBooks and HubSpot, with a short Claude-written note. |

### Revenue Recovery & Admin

Money left on the table and the admin around it: quotes, no-shows, failed payments, contracts, rent, approvals, compliance and repeat customers. Errors go to the shared [Workflow Error Handler](workflow_error_handler).

| # | Workflow | Summary |
|---|----------|---------|
| 82 | [Quote Follow-up Chaser](quote_follow_up_chaser) | Follows up unanswered quotes on day 2 by email, day 5 by text and day 10 with a final email and a HubSpot call task. |
| 83 | [No-Show Rebooking](no_show_rebooking) | Turns a no-show into a rebooking: finds three open calendar slots, lets the client pick one from an email form and books it. |
| 84 | [Failed Payment Recovery](failed_payment_recovery) | Recovers failed Stripe payments with an update-card email and text, a second reminder after 3 days and an owner alert after 7. |
| 85 | [Contract Signature Chaser](contract_signature_chaser) | Reminds clients to sign contracts on days 2, 4 and 7, then creates a HubSpot call task and alerts the owner on day 9. |
| 86 | [Subcontractor Insurance Expiry Tracker](subcontractor_insurance_tracker) | Asks vendors for renewed insurance certificates 30, 14 and 7 days before expiry and flags expired ones as do-not-schedule. |
| 87 | [Client Birthday & Home Anniversary Messages](client_milestone_messages) | Sends Claude-written birthday and home anniversary notes to past clients by email and text. |
| 88 | [Rent Reminder & Late Notice](rent_reminder_late_notice) | Rent reminders 3 days before the due date, late notices with the fee the day after, and a manager alert on day 5. |
| 89 | [Purchase & Expense Approval in Slack](purchase_approval_slack) | Purchase request form with auto-approval under a limit, Slack Approve/Reject buttons above it, and a spend log. |
| 90 | [Webinar Registration & No-Show Replay](webinar_registration_followup) | Webinar sign-up with calendar invite and reminders, then a replay plus offer for attendees and a replay for no-shows. |
| 91 | [Churn-Risk Win-back](churn_risk_winback) | Weekly Claude-written win-back emails with an offer code for customers who have not ordered in 60 days. |

### Client Service & Industry Operations

Work that keeps clients informed and firms compliant, from status updates and offboarding to industry jobs for accounting, wealth, insurance, real estate, construction, law and healthcare. Built on a Settings node per workflow; errors go to the shared [Workflow Error Handler](workflow_error_handler).

| # | Workflow | Summary |
|---|----------|---------|
| 92 | [Weekly Client Status Update](weekly_client_status_update) | Friday status email per client from the week's ClickUp tasks, written by Claude: done, next, and anything waiting on the client. |
| 93 | [Client Offboarding](client_offboarding) | Archives the client folder, marks them former in HubSpot, sends a thank-you with exit survey and posts an access-removal checklist. |
| 94 | [Invoice on Job Complete](job_complete_invoice) | Finds or creates the QuickBooks customer, builds the invoice from job lines, emails it and logs it; $0 jobs are flagged. |
| 95 | [NPS Survey with Detractor Alerts](nps_survey_followup) | Sends an NPS survey after each job; Claude tags comments, detractors go to the owner with a call-back task, promoters get a review link. |
| 96 | [Service Renewal and Upsell Reminders](service_upsell_reminders) | Reminds customers before a repeat service is due, with an optional per-customer upsell, by email and SMS. |
| 97 | [HubSpot to QuickBooks Customer Sync](hubspot_quickbooks_customer_sync) | Hourly one-way sync of HubSpot customers into QuickBooks: creates, updates changed fields, writes the QuickBooks ID back. |
| 98 | [Engagement Letter and Intake](engagement_letter_intake) | Fills and shares the engagement letter, records the client's click-to-accept, then sends the intake form; no answer goes to the partner. |
| 99 | [Monthly Bookkeeping Close](bookkeeping_close_checklist) | Opens a ClickUp close checklist per client on the 1st and turns the team's raw questions into one plain-English email per client. |
| 100 | [Extension and Filing Deadline Reminders](tax_deadline_reminders) | Reminds clients before filing deadlines with what is still missing, and asks the preparer in Slack whether to file an extension. |
| 101 | [Annual Client Review Scheduler](annual_review_scheduler) | Invites clients due for their annual review, skips anyone booked, creates advisor follow-ups and keeps a dated compliance log. |
| 102 | [RMD and Life-Event Reminders](rmd_life_event_reminders) | Flags 59½, Medicare, first-RMD and untaken-RMD milestones to the advisor and saves a Claude-written client email as a Gmail draft. |
| 103 | [Certificate of Insurance Requests](coi_request_handler) | Reads COI request emails with Claude, drafts the certificate from the policy sheet, and replies with the PDF after CSR approval. |
| 104 | [Insurance Quote Comparison Sheet](insurance_quote_comparison) | Quote form to a ranked carrier shortlist from your appetite sheet, written into a new comparison spreadsheet for the agent. |
| 105 | [Claim Status Updates](claim_status_updates) | Emails and texts clients a plain-words claim update when the status changes or a week passes with no news. |
| 106 | [Wire Fraud Guard for Closings](wire_fraud_guard) | Checks closing emails for look-alike senders and changed wire instructions; high risk is held, the team alerted and clients warned. |
| 107 | [Showing Feedback Collector](showing_feedback_collector) | Asks buyer agents for feedback after each showing, summarises it for the seller and flags hot buyers to the listing agent. |
| 108 | [Job Scheduling and Crew Dispatch](crew_dispatch) | Each evening: arrival-window emails to tomorrow's customers, a run sheet text to each crew lead and a dispatch board in Slack. |
| 109 | [Change Order Approvals](change_order_approvals) | Numbers the change order, fills the document, gets the client's approval by email and updates the job budget only when approved. |
| 110 | [Seasonal Service Reminders](seasonal_service_reminders) | Weekly seasonal offers matched to each customer's past services, written by Claude, once per season with a weekly cap. |
| 111 | [Client Intake with Conflict Check](law_intake_conflict_check) | Fuzzy-matches new clients and opposing parties against the conflict index; possible conflicts go to an attorney in Slack. |
| 112 | [Court and Filing Deadline Tracker](court_deadline_tracker) | Computes deadlines from trigger dates with weekend and holiday roll-forward, calendars them, reminds attorneys and escalates overdue ones. |
| 113 | [Time Entry Reminders and Billing Prep](time_entry_billing_prep) | Daily nudge for missing time; at month end a Claude-reviewed prebill per matter with block-billing and vague-entry flags. |
| 114 | [Patient Intake Before the Visit](patient_intake_forms) | Emails new patients an intake form before the visit; answers and insurance card are saved, no patient data goes to AI or Slack. |
| 115 | [Recall Reminders for Checkups](recall_reminders) | Recall email before the checkup is due, a text after, then the front desk call list; booked patients drop out. |

## Stack

Built primarily on **n8n**, with LLM providers (OpenAI, Groq, Google Gemini, Mistral, Anthropic Claude, ElevenLabs), vector stores (Pinecone, Supabase, Qdrant, PGVector), document/OCR tooling (Cradl AI, Gotenberg), and integrations spanning Shopify, WooCommerce, ERPNext, Gmail, Outlook, Slack, WhatsApp, Telegram, Google Workspace, Notion, Airtable, Monday.com, ClickUp, Cal.com, Twilio, Apify, and BambooHR.

## About the author

**Redowan Ahmed Farhan** — AI Automation Engineer building n8n workflows, AI agents, and RAG systems that automate real business operations.

- 💼 LinkedIn — [redowan-ahmed-farhan](https://linkedin.com/in/redowan-ahmed-farhan)
- 🏅 n8n creator profile — [n8n.io/creators/redowanfarhan](https://n8n.io/creators/redowanfarhan/)
- ✉️ Email — redowanfarhan@gmail.com
- 📍 Dhaka, Bangladesh · Open to freelance and full-time automation roles

## License

Released under the [MIT License](LICENSE). Workflows are shared as reference implementations — swap in your own credentials, sheet IDs, and endpoints before running them against production data.

---

⭐ If this saved you time, star the repo and follow [@Redsf](https://github.com/Redsf) for new n8n and AI automation tools.
