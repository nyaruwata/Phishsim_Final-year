from django.core.management.base import BaseCommand
from core.models import FraudTypology, EducationalModule, SimulationScenario, AssessmentQuestion


class Command(BaseCommand):
    help = 'Seed PhishSIM with initial data'

    def handle(self, *args, **kwargs):
        typologies_data = [
            ('phishing', 'Phishing', 'Email and message-based fraud attempts that impersonate legitimate entities.', 'envelope-exclamation', 1),
            ('fake_website', 'Fake Websites & Domain Spoofing', 'Fraudulent websites designed to steal credentials and personal data.', 'globe2', 2),
            ('social_engineering', 'Social Engineering', 'Psychological manipulation tactics used to deceive victims.', 'person-exclamation', 3),
            ('identity_theft', 'Identity Theft', 'Unauthorized acquisition and use of personal identifying information.', 'person-x', 4),
            ('payment_fraud', 'Online Payment Fraud', 'Criminal activities targeting digital financial transactions.', 'credit-card-2-front', 5),
        ]
        for slug, title, desc, icon, order in typologies_data:
            FraudTypology.objects.get_or_create(slug=slug, defaults={'title': title, 'description': desc, 'icon': icon, 'order': order})

        phishing = FraudTypology.objects.get(slug='phishing')
        fake_web = FraudTypology.objects.get(slug='fake_website')
        social_eng = FraudTypology.objects.get(slug='social_engineering')
        identity_theft = FraudTypology.objects.get(slug='identity_theft')

        modules_data = [
            (phishing, 'What is Phishing?', 'Phishing is a cyberattack where fraudsters impersonate trusted organizations to trick you into revealing sensitive information like passwords or financial details.\n\nHow Phishing Works:\nAttackers send deceptive emails, SMS messages (smishing), or voice calls (vishing) that appear to come from a legitimate source. They create urgency to pressure you into acting quickly.\n\nRed Flags:\n- Generic greetings ("Dear Customer")\n- Urgent or threatening language\n- Mismatched or suspicious URLs\n- Requests for passwords or PINs via email\n\nRemember: Legitimate organizations will NEVER ask for your password or PIN via email or SMS.', 1),
            (fake_web, 'Identifying Fake Websites', 'Fake websites are designed to look identical to legitimate sites but steal your credentials.\n\nHow to Spot a Fake Website:\n1. Check the URL carefully - look for typosquatting (zbankk.co.zw vs zbank.co.zw)\n2. HTTPS does NOT guarantee legitimacy - fraudsters also use HTTPS\n3. Look for poor design quality, blurry logos, broken links\n4. Always type URLs manually rather than clicking email links\n5. Use bookmarks for banking sites', 1),
            (social_eng, 'Understanding Social Engineering', 'Social engineering exploits human psychology. Attackers manipulate people by exploiting cognitive biases.\n\nCommon Tactics:\n- Authority: Pretending to be a bank manager or police officer\n- Urgency: "You must act NOW or lose your account"\n- Pretexting: Creating fake scenarios to extract information\n- Vishing: Voice phishing via telephone\n\nProtection:\n- Verify caller identities independently\n- Never share PINs, passwords, or OTPs with anyone\n- Be skeptical of unsolicited contacts\n- Hang up and call back using official numbers', 1),
        ]
        for typology, title, content, order in modules_data:
            EducationalModule.objects.get_or_create(typology=typology, title=title, defaults={'content': content, 'order': order})

        scenarios_data = [
            (phishing, 'Urgent FBC Bank Account Verification',
             'FROM: security@fbc-bank-secure.com\nSUBJECT: URGENT: Your FBC Bank Account Has Been Compromised\n\nDear Valued Customer,\n\nOur security systems detected unauthorized access on your account. Verify your details within 24 HOURS or face PERMANENT suspension.\n\nClick here: http://fbc-secure-verify.co/login\n\nYou will need to provide your full account number, internet banking password, and OTP from your phone.',
             True, 'Suspicious sender domain (fbc-bank-secure.com not fbc.co.zw), Requests password and OTP via email, 24-hour deadline creates artificial urgency, Generic greeting, Suspicious link URL',
             'This is a phishing email. FBC Bank\'s real domain is fbc.co.zw. Legitimate banks NEVER ask for passwords or OTPs via email.', 'hard', 15),
            (phishing, 'EcoCash Transaction Confirmation',
             'FROM: notifications@ecocash.co.zw\nSUBJECT: Transaction Confirmation - $50.00\n\nHello,\n\nYour EcoCash transaction has been processed successfully.\nAmount: USD 50.00 | Recipient: DELTA BEVERAGES | Ref: TXN-2024-88421\n\nIf you did not authorize this, call *151# or visit your nearest Econet shop.\n\nEcoCash Team',
             False, '', 'This is a legitimate EcoCash notification. The sender domain matches, no personal information is requested, and real contact methods are provided.', 'easy', 10),
            (fake_web, 'ZimSwitch Verification SMS',
             'SMS FROM: ZimSwitch Security\n"Your ZimSwitch card has been flagged. Verify at: http://zimswitch-secure-portal.net/verify"\n\nThe page looks like ZimSwitch and asks for:\n- Card Number (16 digits)\n- Expiry Date and CVV\n- Internet Banking Password\n- National ID Number',
             True, 'Fake domain (.net instead of .co.zw), Requests CVV and banking password together, Requests National ID, Combination of card details + password is a clear fraud indicator',
             'Fake website attack. Real ZimSwitch domain is zimswitch.co.zw. No legitimate institution asks for CVV + banking password + National ID on one page.', 'medium', 12),
            (social_eng, 'Phone Call from Bank Manager',
             'Caller: "I\'m Mr. Tapiwa Moyo, CBZ Bank Fraud Investigation Manager. We detected someone in South Africa trying to transfer $2,000 from your account 20 minutes ago. We blocked it, but I need your internet banking password and the OTP that will be sent to your phone to secure your account. I already have your account details - I just need you to confirm them."',
             True, 'Requests internet banking password (banks never ask this), Requests OTP over phone, Creates false urgency, Claims to already have details to appear credible',
             'Vishing (voice phishing) attack. NEVER share your password or OTP with anyone claiming to be from your bank. Hang up and call your bank directly using their official number.', 'hard', 15),
            (identity_theft, 'ZIMRA Tax Refund SMS',
             'FROM: +263 77 123 4567\nMESSAGE: ZIMRA TAX REFUND: You are entitled to a ZWL 15,000 tax refund. Provide your National ID, date of birth, and bank account details at: http://zimra-refunds.info\n\nClaim expires in 48 hours.',
             True, 'Unofficial sender number (not ZIMRA shortcode), Fake domain (zimra-refunds.info not zimra.co.zw), Requests National ID + bank details via SMS, 48-hour time pressure',
             'Identity theft phishing. ZIMRA\'s domain is zimra.co.zw. Government agencies do not notify citizens of refunds via SMS with links to provide personal details.', 'medium', 12),
        ]
        for typology, title, content, is_fraudulent, indicators, explanation, difficulty, points in scenarios_data:
            SimulationScenario.objects.get_or_create(
                typology=typology, title=title,
                defaults={'scenario_content': content, 'is_fraudulent': is_fraudulent, 'fraud_indicators': indicators,
                          'explanation': explanation, 'difficulty': difficulty, 'points': points}
            )

        questions_data = [
            (phishing, 'Which is the strongest indicator of a phishing email?',
             'Email contains a promotional offer', 'Sender domain slightly differs from real company (e.g. fbc-bank.com vs fbc.co.zw)',
             'Email was sent on a weekend', 'Email contains the company logo', 'B',
             'Fraudsters use typosquatting (look-alike domains) to impersonate companies. Always verify the exact sender domain.'),
            (phishing, 'A caller claiming to be from your bank asks for your OTP. What do you do?',
             'Provide it — they are from the bank', 'Ask for employee ID first, then provide OTP',
             'Refuse and hang up', 'Ask them to call back', 'C',
             'OTPs should NEVER be shared with anyone, including people claiming to be bank employees.'),
            (fake_web, 'An SMS links to "ecocash-secure.com" to verify your account. This is most likely:',
             'A legitimate EcoCash security update', 'A fake website — EcoCash\'s real domain is ecocash.co.zw',
             'Fine because it contains the word ecocash', 'EcoCash uses different domains sometimes', 'B',
             'EcoCash\'s official domain is ecocash.co.zw. Any other domain is fake, even if it contains "ecocash".'),
            (social_eng, '"Only 3 spots remaining — act NOW!" uses which social engineering technique?',
             'Authority', 'Reciprocity', 'Scarcity/Urgency', 'Social Proof', 'C',
             'Artificial scarcity and urgency bypasses rational thinking. Always pause before acting on urgent financial requests.'),
            (identity_theft, 'Which combination is MOST dangerous if stolen together?',
             'Your name and city', 'National ID + date of birth + bank account details',
             'Email address + phone number', 'Employer and job title', 'B',
             'This combination enables identity theft, loan fraud, and account takeover.'),
            (phishing, 'What is spear phishing?',
             'Phishing with fishing themes', 'Targeted phishing using personalized information about the victim',
             'Phishing via telephone', 'Phishing targeting large companies only', 'B',
             'Spear phishing is personalized — it uses your name, employer, or recent activity to seem credible.'),
            (fake_web, 'A website has a padlock and HTTPS. Does this guarantee the site is safe?',
             'Yes — HTTPS means the site is legitimate', 'No — HTTPS only means the connection is encrypted, not that the site is real',
             'Yes — only real companies get HTTPS', 'Only if the padlock is green', 'B',
             'Fraudsters regularly obtain free HTTPS certificates. Always verify the domain name carefully.'),
            (phishing, 'What does "smishing" refer to?',
             'Phishing via email', 'Phishing via fake websites', 'Phishing via SMS text messages', 'Phishing via phone calls', 'C',
             'Smishing = SMS phishing. Fraudsters send fraudulent text messages to trick victims into clicking links or calling fake numbers.'),
        ]
        for typology, question, opt_a, opt_b, opt_c, opt_d, correct, explanation in questions_data:
            AssessmentQuestion.objects.get_or_create(
                typology=typology, question_text=question,
                defaults={'option_a': opt_a, 'option_b': opt_b, 'option_c': opt_c,
                          'option_d': opt_d, 'correct_answer': correct, 'explanation': explanation}
            )

        self.stdout.write(self.style.SUCCESS('PhishSIM seed data loaded!'))
