"""Stage bands for the headline workflows: (title, note, first node of the stage)."""

STAGES = {
    'rag_internal_knowledge_chatbot': [
        ('Collect', 'every night at 2am', 'Nightly Sync (2am)'),
        ('Combine', 'one list of docs', 'Combine Doc Sources'),
        ('Read', 'one doc at a time', 'Process Each Doc'),
        ('Index', 'into Pinecone', 'Pinecone: Insert Docs'),
    ],
    'linkedin_post_scraper': [
        ('Collect', 'once per run', 'On form submission'),
        ('Judge', 'for every post', 'Loop Over Items'),
        ('Publish', 'relevant only', 'Rewrite post'),
    ],
    'inbox_triage_slack_approval': [
        ('Collect', 'new inbox mail', 'New Inbox Email'),
        ('Draft', 'one email at a time', 'One Email at a Time'),
        ('Approve', 'a person decides', 'Approve Reply'),
        ('Send', 'only if approved', 'Send Reply'),
    ],
    'employee_onboarding_automation': [
        ('Intake', 'new hire form', 'Onboarding Form'),
        ('Write', 'all messages', 'Write All Messages'),
        ('Attach', 'handbook and policy', 'Download Handbook'),
        ('Deliver', 'mail, Slack, sheet', 'Welcome Email → New Hire'),
    ],
    'ai_linkedin_content_machine': [
        ('Gather', 'news and trends', 'When clicking ‘Execute workflow’'),
        ('Write', 'draft the post', 'For text content'),
        ('Check', 'quality gate', 'Quality Gate Check'),
        ('Publish', 'image, then post', 'Image generation'),
    ],
    'missed_call_reply_classifier': [
        ('Receive', 'SMS reply', 'Twilio Incoming SMS'),
        ('Classify', 'what they want', 'Classify Reply'),
        ('Tag', 'one of five', 'Tag: Urgent'),
        ('Notify', 'the team', 'Post Reply to Slack'),
    ],
    'ai_review_reputation_manager': [
        ('Gather', 'every hour', 'Every Hour'),
        ('Draft', 'one review at a time', 'Process Each Review'),
        ('Approve', 'a person decides', 'Negative Review?'),
        ('Publish', 'on the right site', 'Google Review?'),
    ],
    'restaurant_voice_agent_tools': [
        ('Receive', 'call from voice agent', 'Voice Agent Tool Call'),
        ('Route', 'pick the tool', 'Route by Tool'),
        ('Answer', 'menu, tables, booking', 'Read Menu'),
    ],
}
