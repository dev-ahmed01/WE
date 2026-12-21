"""Shared form presentation only. Retain field IDs, values, validators and handlers."""
import re

MAIN_IDS = {"home":"eqForm","workspaces":"enquiryForm","category":"enquiry-form","one-person":"officeEnquiry","private-office":"officeEnquiry"}
PANEL_CLASSES = {"home":"fm","workspaces":"form-card","category":"enquiry-panel","one-person":"form-shell","private-office":"form-shell"}

def add_class(tag, value):
    m = re.search(r'\bclass="([^"]*)"', tag)
    if m:
        return tag[:m.start(1)]+m.group(1)+" "+value+tag[m.end(1):]
    return tag[:-1]+' class="'+value+'">'

def apply_shared_forms(body, key):
    main_id = MAIN_IDS[key]
    panel = PANEL_CLASSES[key]
    pattern = r'<div\b[^>]*\bclass="[^"]*\b'+re.escape(panel)+r'\b[^"]*"[^>]*>'
    body, n = re.subn(pattern, lambda m: add_class(m.group(), "we-form-panel"), body, count=1)
    if n != 1:
        raise SystemExit("Shared form panel not found: "+key)
    # Home and Workspaces use the same heading hierarchy and introductory copy as the other two.
    if key in ("home", "workspaces"):
        pattern = r'(<div\b[^>]*class="[^"]*\bwe-form-panel\b[^"]*"[^>]*>\s*)(<h3>Enquire about a workspace</h3>)'
        body,n = re.subn(pattern, lambda m:m.group(1)+'<p class="we-form-kicker">Let\'s talk</p>'+m.group(2)+'<p class="we-form-intro">Tell us what you need and our team will get in touch shortly.</p>', body, count=1)
        if n!=1:
            raise SystemExit("Missing shared enquiry heading: "+key)

    def update(m):
        form = m.group()
        tag = re.match(r'<form\b[^>]*>', form).group()
        id_match = re.search(r'\bid="([^"]+)"', tag)
        fid = id_match.group(1) if id_match else ""
        if fid not in (main_id, "mform", "subscribe-form"):
            return form
        form = add_class(tag, "we-form we-form-main" if fid == main_id else "we-form we-form-modal") + form[len(tag):]
        # Home main form has standalone labels. Group each label/control/error,
        # keeping the original input + error sibling relationship.
        if fid=="eqForm":
            pattern = r'(<label\b[^>]*>[\s\S]*?</label>\s*(?:<input\b[^>]*>|<select\b[^>]*>[\s\S]*?</select>|<textarea\b[^>]*>[\s\S]*?</textarea>)(?:\s*<div class="er">[\s\S]*?</div>)?)'
            form,n=re.subn(pattern,lambda p:'<div class="we-field">'+p.group(1)+'</div>',form,count=5)
            if n != 5: raise SystemExit("Unexpected home enquiry controls")
        else:
            form=re.sub(r'<div class="field([^"]*)">',lambda p:'<div class="field'+p.group(1)+' we-field">',form)
            form=re.sub(r'<label class="fld">','<label class="fld we-field">',form)
        # Empty placeholders become internal labels. Never modify select values,
        # nonempty default selections, hidden inputs, checkbox or consent copy.
        form=re.sub(r'(<(?:input|textarea)\b[^>]*?)placeholder="[^"]*"',
                    lambda p:p.group(1)+'placeholder=" "',form)
        form=re.sub(r'(<option\b[^>]*\bvalue=""[^>]*>)[^<]*(</option>)',r'\1\2',form)
        return form
    body=re.sub(r'<form\b[\s\S]*?</form>',update,body)
    if 'we-form we-form-main' not in body:
        raise SystemExit("Missing main enquiry form: "+key)
    return body


def standardise_contact_fields(body):
    """Required email and WhatsApp label for every existing enquiry form.
    Keep legacy field IDs, API payload names and submission handlers."""
    def patch(match):
        form = match[0]
        form = re.sub(r'(<label\b[^>]*>)(?:Phone(?: number)?|Mobile number)(?:\s*<span[^>]*>[\s\S]*?</span>|\s*\*)?(\s*</label>)', r'\1WhatsApp number\2', form, flags=re.I)
        form = re.sub(r'(<label\b[^>]*>)(?:Work email|Email)(?:\s*<[^>]+>\s*\(optional\)\s*</[^>]+>|\s*\(optional\))?(\s*</label>)', r'\1Email\2', form, flags=re.I)
        form = re.sub(r'(<span>)(?:Work email \(optional\)|Phone)(</span>)', lambda m:m[1]+("Email" if "email" in m[0].lower() else "WhatsApp number")+m[2], form)
        def email_required(m):
            tag=m[0]
            if not re.search(r'\brequired(?:\s|=|/?>)',tag):
                tag=tag[:-2]+' required />' if tag.endswith('/>') else tag[:-1]+' required>'
            return tag
        # The homepage's legacy JS already validates these fields; expose the
        # same requirement to native semantics and the shared visual marker.
        form = re.sub(r'<input\b(?=[^>]*\bid="(?:eqN|eqP)")[^>]*>', email_required, form)
        return re.sub(r'<input\b(?=[^>]*\btype="email")[^>]*>', email_required, form)
    return re.sub(r'<form\b[^>]*>[\s\S]*?</form>',patch,body)

# Shared visible field set; preserve existing IDs, choice-dependent scripts and lead source.
TEAM_OPTIONS = ["Just me", "2 – 5", "6 – 15", "15+"]
WORKSPACE_OPTIONS = ["Coworking", "One Person Office", "Private Office", "Team Office", "Managed office", "Meeting Rooms", "Day Pass", "Virtual Office", "Enterprise & GCC", "Other"]

def align_enquiry_fields(body, key):
    fid = MAIN_IDS[key]
    team, workspace, requirements = {"home":("eqT","eqW","eqR"),"workspaces":("team","type","message"),"category":("team","interest","categoryRequirements"),"one-person":("timeline","officeSelect","requirements"),"private-office":("timeline","officeSelect","requirements")}[key]
    pattern = r'<form\b[^>]*\bid="'+fid+r'"[^>]*>[\s\S]*?</form>'
    def patch(m):
        form = m[0]
        # Keep old option values available for earlier property/service-selection scripts,
        # but offer the same visible choices in the same order on every enquiry.
        def options(field_id, label, choices):
            nonlocal form
            form = re.sub(r'(<label\b[^>]*\bfor="'+field_id+r'"[^>]*>)[\s\S]*?(</label>)', lambda x:x[1]+label+x[2], form, count=1)
            def select(x):
                tag = re.sub(r'\srequired(?:="[^"]*")?', '', x[1])
                legacy = re.findall(r'<option(?:\s[^>]*)?>([^<]+)</option>', x[2])
                existing = [v for v in legacy if v.strip() and v not in choices]
                return tag+'<option value=""></option>'+''.join('<option>'+v.replace('&','&amp;')+'</option>' for v in choices)+''.join('<option hidden>'+v+'</option>' for v in existing)+x[3]
            form = re.sub(r'(<select\b[^>]*\bid="'+field_id+r'"[^>]*>)([\s\S]*?)(</select>)',select,form,count=1)
        options(team,"Team size",TEAM_OPTIONS)
        options(workspace,"Workspace type",WORKSPACE_OPTIONS)
        if key == "category":
            form = form.replace('<input id="interest-detail"', '<div class="field full we-field"><label for="categoryRequirements">Any specific requirements? (optional)</label><textarea id="categoryRequirements" name="requirements" placeholder=" "></textarea></div><input id="interest-detail"',1)
        if key in ("one-person", "private-office"):
            # The selected property remains available to the enquiry handler but
            # is not an additional visible field on this embedded form.
            form = re.sub(r'(<div class="[^"]*we-field[^"]*")(?=>\s*<label for="locationSelect">)',r'\1 hidden',form,count=1)
            form = re.sub(r'(<select\b[^>]*\bid="locationSelect"[^>]*)(>)',lambda x:re.sub(r'\srequired(?:="[^"]*")?', '', x[1])+x[2],form,count=1)
            form = form.replace('<option>Help me choose</option></select>', '<option selected>Help me choose</option></select>',1)
            # Match the home order: team size then workspace type.
            form = re.sub(r'(<div class="[^"]*we-field[^"]*">\s*<label for="officeSelect">[\s\S]*?</div>)(\s*)(<div class="[^"]*we-field[^"]*">\s*<label for="timeline">[\s\S]*?</div>)',r'\3\2\1',form,count=1)
        form = re.sub(r'(<label\b[^>]*\bfor="'+requirements+r'"[^>]*>)[\s\S]*?(</label>)',r'\1Any specific requirements? (optional)\2',form,count=1)
        return form
    body,n = re.subn(pattern,patch,body,count=1)
    if n != 1: raise SystemExit("Shared enquiry missing: "+key)
    if key=="category":
        body = body.replace("detail:f.elements.namedItem('detail').value}", "detail:f.elements.namedItem('detail').value,requirements:f.elements.namedItem('requirements').value}")
        body = body.replace("'Selected option: '+(f.elements.namedItem('detail').value||'Not specified')", "'Selected option: '+(f.elements.namedItem('detail').value||'Not specified'),'Requirements: '+f.elements.namedItem('requirements').value")
        # The earlier checklist also collects just these three contact fields.
        body = re.sub(r'<div class="[^"]*we-field[^"]*"><label for="sub-team">[\s\S]*?</div>', '<div class="field we-field"><label for="sub-email">Email</label><input id="sub-email" name="email" type="email" autocomplete="email" placeholder=" " required></div>', body,count=1)
        body = body.replace("'Team size: '+f.elements.team.value", "'Email: '+f.elements.email.value").replace("teamSize:f.elements.team.value", "email:f.elements.email.value")
        body = re.sub(r'<label class="checkboxline">[\s\S]*?</label>', '<p class="we-dedicated-privacy">By submitting, you agree to our <a href="/legal/privacy-policy/">Privacy Policy</a>.</p>', body, count=1)
        body = body.replace("if($('#sub-consent').checked){", "{").replace("We only contact you if you opt in above.", "Our team will help you with your workspace enquiry.")
    return body
