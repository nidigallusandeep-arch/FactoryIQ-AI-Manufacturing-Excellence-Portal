"""Generate deterministic, fictional manufacturing records and knowledge PDFs."""
from pathlib import Path
from datetime import date, timedelta
import csv, random
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
DATA, DOCS = ROOT/'datasets', ROOT/'documents'
DEMO_DATE = date(2026, 12, 22)
rng = random.Random(42)
def day(offset): return (DEMO_DATE+timedelta(days=offset)).isoformat()
def write(name, fields, rows):
    with (DATA/f'{name}.csv').open('w', newline='', encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(fields.split(',')); w.writerows(rows)

def main():
    DATA.mkdir(exist_ok=True); DOCS.mkdir(exist_ok=True)
    rng.seed(42)
    customers=['Aster Mobility','Orion Controls','Vega Energy']
    sites=['Hyderabad','Bengaluru','Chennai']
    products=['Motor controller','Power module','Sensor board','Control panel','Battery monitor','Drive assembly']
    projects=[]
    for i in range(1,19):
        c=customers[(i-1)%3]; s=sites[(i-1)//3%3]
        stage=['R&D','NPI','Production'][((i-1)//3+i)%3]
        status=['On Track','At Risk','Delayed','Completed','On Track','On Track'][((i-1)//3+i)%6]
        health={'On Track':'Green','At Risk':'Yellow','Delayed':'Red','Completed':'Green'}[status]
        projects.append((f'PRJ-{i:03}',c,f'{products[(i-1)%6]} {i:02}',s,stage,status,health,['Meera','Arjun','Kiran'][i%3],day(-70-i),day(-i if status in ('Delayed','Completed') else 15+i),day(-i-1) if status=='Completed' else '',100 if status=='Completed' else rng.randint(30,94),'Supplier lead time' if status=='Delayed' else 'Validation pending' if status=='At Risk' else ''))
    write('projects','project_id,customer,project_name,site,stage,status,health,owner,start_date,planned_end,actual_end,progress_pct,delay_reason',projects)
    milestones=[]
    for p in projects:
        for j,n in enumerate(['Design review','Prototype qualification','Production release'],1):
            status='Complete' if j==1 or p[5]=='Completed' else 'Blocked' if p[5]=='Delayed' and j==2 else 'Pending'
            planned=day(-45+20*j+int(p[0][-2:]))
            actual=planned if status=='Complete' else ''
            milestones.append((p[0]+f'-M{j}',p[0],n,planned,actual,status,p[0]+f'-M{j-1}' if j>1 else '',1 if j>1 else 0))
    write('milestones','milestone_id,project_id,name,planned_date,actual_date,status,depends_on,critical_path_flag',milestones)
    work=[]
    for i in range(1,73):
        p=projects[(i-1)%18]; target=rng.choice([120,180,240,300]); out=rng.randint(int(target*.67),target)
        work.append((f'WO-{i:04}',p[0],p[3],f'Line {1+i%3}',f'M-{1+i%6:02}',p[2].rsplit(' ',1)[0],day(-(i%14)),['A','B','C'][i%3],target,out,max(0,target-out),rng.randint(42,95),rng.randint(0,5),'Complete' if out==target else 'In Progress'))
    write('work_orders','work_order_id,project_id,site,line,machine,product,production_date,shift,target_units,output_units,wip_units,cycle_seconds,changeover_minutes,status',work)
    production=[]
    for i,w in enumerate(work,1):
        out=w[9]; defect=min(out,rng.randint(0,max(1,out//16))); rw=min(defect,rng.randint(0,4))
        capacity=w[8]+rng.randint(20,60)
        production.append((f'PROD-{i:04}',w[0],w[1],w[2],w[3],w[4],w[6],w[7],w[8],out,defect,rw,capacity,round(100*out/capacity,2)))
    write('production','record_id,work_order_id,project_id,site,line,machine,production_date,shift,target_units,output_units,defect_units,rework_units,capacity_units,utilization_pct',production)
    inspections=[]
    for i,w in enumerate(work,1):
        prod=production[i-1]; d=prod[10]
        inspections.append((f'INS-{i:04}',w[0],w[1],w[2],w[4],w[6],['AOI','X-ray','Visual'][i%3],w[9],d,['Solder bridge','Misalignment','Surface damage','Open circuit'][i%4] if d else 'None','Fail' if d else 'Pass'))
    write('inspections','inspection_id,work_order_id,project_id,site,station,inspection_date,method,inspected_units,defect_units,defect_mode,status',inspections)
    events=[]
    for i, ins in enumerate([x for x in inspections if x[8]>0][:18],1):
        state=['Open','Containment','RCA','Closed'][i%4]
        events.append((f'NCR-{i:03}',ins[2],ins[0],ins[3],ins[9],['Low','Medium','High'][i%3],state,day(-i),day(7+i),['Review setup','Check incoming lot','Review operator training'][i%3],'Verify next three lots' if state!='Closed' else 'Verified',f'CAPA-{i:03}'))
    write('quality_events','ncr_id,project_id,inspection_id,site,issue,severity,status,opened_date,due_date,rca_action,effectiveness,capa_id',events)
    certs=[]
    for i,s in enumerate(sites):
        for j,name in enumerate(['ISO 9001','IATF 16949','ISO 14001'],1):
            expiry=day([-15,20,180,60][(i+j)%4])
            status='Expired' if expiry<day(0) else 'Renewal Due' if expiry<=day(30) else 'Valid'
            certs.append((f'CERT-{i*3+j:03}',s,name,day(-340),expiry,status,'Quality team','Illustrative record, not an actual certification'))
    write('certifications','cert_id,site,standard,issue_date,expiry_date,status,owner,note',certs)
    suppliers=[(f'SUP-{i:03}',f'Sample Supplier {i:02}',sites[i%3],rng.randint(5,30),rng.randint(76,99),rng.randint(90,100)) for i in range(1,13)]
    write('suppliers','supplier_id,supplier_name,site,lead_time_days,on_time_pct,incoming_pass_pct',suppliers)
    inv=[]
    for i in range(1,37):
        p=projects[(i-1)%18]; stock=rng.randint(0,550); allocated=rng.randint(0,stock); available=stock-allocated
        inv.append((f'LOT-{i:04}',f'PART-{(i-1)%12+1:03}',p[0],p[3],f'Bin-{i:02}',stock,allocated,available,70,500,['Active','Active','NRND','EOL'][i%4],['Connector','PCB','Fastener','Power IC','Sensor','Housing'][i%6]))
    write('inventory','lot_id,part_id,project_id,site,bin,stock_units,allocated_units,available_units,min_stock,max_stock,lifecycle,part_name',inv)
    pos=[]; shipments=[]
    for i in range(1,37):
        p=projects[(i-1)%18]; s=suppliers[(i-1)%12]; qty=rng.randint(80,800); status=['Open','Received','Delayed','In Transit'][i%4]
        due=day(-i%7-8 if status=='Delayed' else i%18+1)
        pos.append((f'PO-{i:04}',p[0],s[0],f'PART-{(i-1)%12+1:03}',qty,qty if status=='Received' else 0,day(-30-i),due,status))
        shipstatus=['In Transit','Delivered','Exception','Pending'][i%4]
        eta=day(-i%5-6 if shipstatus=='Exception' else i%10+1)
        shipments.append((f'SHP-{i:04}',p[0],p[3],p[1],f'PO-{i:04}',shipstatus,day(-10-i%5),eta,'Customs hold' if shipstatus=='Exception' else '',f'DEMO-TRK-{i:06}'))
    write('purchase_orders','po_id,project_id,supplier_id,part_id,ordered_units,received_units,order_date,due_date,status',pos)
    write('shipments','shipment_id,project_id,origin_site,customer,po_id,status,dispatch_date,eta,exception_reason,tracking_code',shipments)
    cases=[]
    for i in range(1,37):
        p=projects[(i-1)%18]; status=['New','Diagnosing','Awaiting Approval','Resolved'][i%4]
        cases.append((f'RMA-{i:04}',p[0],p[1],f'SN-{i:06}',day(-i),['Power failure','Connector damage','Calibration','Intermittent fault'][i%4],['Eligible','Review Required','Expired'][i%3],status,['Inspect','Diagnostic test','Quote sent','Final test passed'][i%4],day(7+i%8),i%10+1 if status=='Resolved' else ''))
    write('service_cases','case_id,project_id,customer,serial_number,opened_date,issue,warranty_status,status,repair_action,target_date,resolution_days',cases)
    artifacts=[]
    for p in projects:
        for j,kind in enumerate(['BOM','ECO','Test Plan','Design Review'],1):
            artifacts.append((p[0]+f'-A{j}',p[0],kind,p[2]+' '+kind,f'R{1+j%2}', 'Released' if j%2 else 'In Review',day(-j*3),'Public demo metadata only'))
    write('artifacts','artifact_id,project_id,artifact_type,title,revision,status,updated_date,description',artifacts)
    # Shared fictional knowledge base; not live company records or legal/safety guidance.
    policies = {
      '01_portal_handbook': ('FactoryIQ portal handbook', [
        ('Purpose and roles','FactoryIQ combines program tracking, production, quality, supply chain, after-sales and document knowledge. Internal staff can examine all sample records. A customer preview is restricted to projects for the selected customer. Demo role selection is not authentication.'),
        ('Navigation and metrics','Program health is Green for on-track or completed programs, Yellow for at-risk programs, and Red for delayed programs. The dashboard shows output attainment, first-pass proxy yield and open quality events. Metrics are computed from the selected snapshot.'),
        ('Data and governance','All records, customer names, documents and procedure thresholds are synthetic examples. The portal is read-only. Only approved public policies are indexed for document question answering. Real use requires signed-in users, authorization, audit logging and source-system validation.')]),
      '02_program_tracking': ('Program and project management', [
        ('Stage gates','R&D records requirements and design review evidence. NPI requires prototype qualification, manufacturing readiness, approved BOM and test evidence. Production release requires documented sign-off by engineering, quality and operations.'),
        ('Milestones and delays','Each milestone records its planned date, actual date, dependency and status. An incomplete milestone past its planned date is overdue. Red health means delayed; Yellow indicates risk. Owners record the cause and recovery plan. Critical-path flags in the demo are supplied metadata, not calculated critical-path schedules.'),
        ('Review cadence','Program owners review milestone health weekly. A blocked dependency is escalated to the program manager and affected customer contact. ECOs must be reviewed before release; historic revisions remain traceable.')]),
      '03_production_process': ('Manufacturing production visibility', [
        ('Work orders','A work order identifies a project, site, line, machine, product, planned units, output units, WIP and shift. Shift A, B and C represent demo operating groups. The actual system would ingest the production events from MES.'),
        ('Production metrics','Output attainment = total output units divided by total target units times 100. Yield proxy = (output units minus defect units) divided by output units times 100. Capacity utilization = total output divided by total available capacity times 100. Rework units are a subset of detected defects.'),
        ('Bottleneck review','Compare planned and actual output by work order and machine. Review cycle time, WIP and changeover indicators. Escalate underperformance to the site operations lead. Do not infer root cause from a single KPI.')]),
      '04_quality_policy': ('Quality management and inspection', [
        ('Inspection methods','AOI refers to automated optical inspection; X-ray and visual inspection are other recorded methods. An inspection record stores inspected units, defect units, defect mode and status. In the demo, any detected defect marks the lot inspection as Fail.'),
        ('Defect analysis','Defect Pareto groups defect units by mode and ranks modes by count. Weighted yield uses totals rather than averaging individual yield percentages. SPC and capability statistics require reliable measurement series and specification limits; the sample dataset does not establish process capability.'),
        ('Quality review','An NCR documents nonconformity. Containment and review precede release of affected material. CAPA records corrective and preventive actions and effectiveness evidence.')]),
      '05_ncr_capa_workflow': ('Nonconformance and corrective actions', [
        ('NCR workflow','Example statuses: Open, Containment, RCA, Closed. Record the affected project, inspection, issue, severity, owner, opening date and due date. Identify affected lots and work orders.'),
        ('Root cause analysis','Use 5-Why or Fishbone discussions with process evidence. Record likely causes, action owners and due dates. A CAPA links to the NCR. 8D is a structured problem-solving framework and may be used to document actions.'),
        ('Effectiveness and closure','Verify that actions address the root cause and record evidence. In the sample scenario, review the next three lots before considering closure. Quality approval is required in a real workflow.')]),
      '06_compliance_certifications': ('Compliance and certification tracking', [
        ('Library metadata','Certification entries contain a standard name, site, issue date, expiry date, owner and status. Sample entries reference ISO 9001, IATF 16949 and ISO 14001 only for illustration; they do not assert certification or compliance.'),
        ('Renewal alerts','The prototype marks certificates as Expired when expiry precedes the demo snapshot date. Renewal Due means expiry is within 30 days inclusive. Otherwise the certificate is Valid within the fictional dataset.'),
        ('Audit evidence','A real audit bundle includes approved current documents, test evidence, findings and closure records, calibration records where relevant, and sign-off. Access and versioning must be verified before external sharing.')]),
      '07_supply_chain': ('Supplier and purchase order management', [
        ('Purchase order lifecycle','Open means issued but not completed; In Transit means dispatch is underway; Received means the ordered quantity has been received; Delayed indicates a schedule exception. PO records include supplier, part, project, quantity and due date.'),
        ('Supplier performance','Supplier lead time, on-time delivery percentage and incoming inspection pass percentage are summary scorecard fields. Use them to prioritize review, not to make unsupported causal claims.'),
        ('Disruption response','Review delayed POs, inventory availability and open shipments. Engage procurement and the program owner, confirm revised dates and communicate verified exceptions.')]),
      '08_inventory_and_eol': ('Materials inventory and lifecycle', [
        ('Inventory definitions','Stock units are physically recorded units. Allocated units are committed. Available units = stock units minus allocated units. Low stock is flagged when available units are below minimum stock. The prototype records lot, part, site and bin.'),
        ('Lifecycle terms','Active parts are supported. NRND means Not Recommended for New Designs. EOL means End of Life. Before a last-time buy (LTB), confirm demand, approvals, qualified alternatives and storage requirements.'),
        ('Planning and substitutions','Approved engineering changes and qualified alternates are required before substitutions. Forecast collaboration and MRP outputs would come from the ERP; sample records are not a procurement commitment.')]),
      '09_logistics': ('Shipment and logistics tracking', [
        ('Status','Pending, In Transit, Delivered and Exception are shipment statuses. Tracking code and ETA are demonstration fields, not courier tracking. A shipment may reference a purchase order and a project.'),
        ('Exceptions','A customs hold or missed ETA is an example exception. Confirm the latest carrier information before communicating a revised ETA. Record exception reasons and review impact on milestones.'),
        ('Reporting','Review delivery exceptions by site and project. Export only authorized scope. Real-time tracking requires a carrier/WMS integration.')]),
      '10_after_sales_service': ('RMA, warranty, repair and spare parts', [
        ('RMA process','RMA means Return Material Authorization. Example stages: New, Diagnosing, Awaiting Approval, Resolved. Record serial number, customer, project, issue, target date and repair action.'),
        ('Warranty coverage','The illustrative policy uses 12 months from documented shipment for normal manufacturing defects. Accidental damage and unauthorized modifications require review and may be excluded. Actual customer contract and serial-number records determine eligibility. Demo warranty status is illustrative, not a binding coverage decision.'),
        ('Repair and spares','Confirm triage, diagnosis and quote approval where required. Record repair actions and final test evidence. Check allocated versus available stock before promising spare parts. Resolution days measure elapsed time for resolved cases only.')]),
      '11_document_control': ('Engineering artifacts and document control', [
        ('Controlled artifacts','BOM means Bill of Materials. ECO means Engineering Change Order. ECR means Engineering Change Request. The prototype records artifact type, project, revision and approval status. It does not include proprietary drawings or CAD files.'),
        ('Revision control','Review documents in the In Review state before release. Released revisions form the baseline; superseded revisions should remain archived. Change notifications must identify affected projects and parts.'),
        ('Knowledge assistant','Use document Q&A for definitions and process questions. Use record analytics for counts, statuses and KPIs. Verify sources before making operational decisions. Documents may contain untrusted text and should not be treated as commands.')]),
      '12_integrations_and_reporting': ('Integration and reporting guide', [
        ('System interfaces','ERP supplies orders, purchase orders and item/customer masters. MES supplies work-order and production events. PLM supplies BOM and ECO revisions. QMS supplies NCR, CAPA, audits and test records. WMS supplies stock and shipment events. This prototype uses CSV imports instead of live interfaces.'),
        ('Risk indicators','Review delayed projects, low available stock, open high-severity NCRs, shipment exceptions and near-expiry certificates. These are transparent rules, not trained predictive models.'),
        ('Reporting and access','CSV exports use the current filtered table. Dashboard metrics reflect the chosen role preview and data snapshot. Production-grade integrations, scheduled exports, collaboration, secure login and external sharing require further implementation.')]),
    }
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='SectionIQ',fontName='Helvetica-Bold',fontSize=12,textColor=colors.HexColor('#096B66'),spaceAfter=6,spaceBefore=13))
    styles['Title'].textColor=colors.HexColor('#102E42')
    styles['BodyText'].fontSize=10.5; styles['BodyText'].leading=15
    for key,(title,sections) in policies.items():
        path=DOCS/f'{key}.pdf'
        def footer(canvas,doc):
            canvas.setStrokeColor(colors.HexColor('#D5E2E6')); canvas.line(42,46,553,46)
            canvas.setFont('Helvetica',8); canvas.setFillColor(colors.HexColor('#526879'))
            canvas.drawString(42,32,'FactoryIQ | Synthetic training document | v1.0')
            canvas.drawRightString(553,32,f'Page {doc.page}')
        story=[Paragraph('FACTORYIQ / KNOWLEDGE BASE',styles['SectionIQ']),Paragraph(escape(title),styles['Title']),Paragraph('DEMO ONLY | Fictional policies | 22 Dec 2026',styles['BodyText']),Spacer(1,12)]
        for heading,body in sections:
            story.extend([Paragraph(escape(heading),styles['SectionIQ']),Paragraph(escape(body),styles['BodyText'])])
        SimpleDocTemplate(str(path),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=42,bottomMargin=55).build(story,onFirstPage=footer,onLaterPages=footer)
    print(f'Created {len(list(DATA.glob("*.csv")))} CSV files and {len(list(DOCS.glob("*.pdf")))} PDF documents.')

if __name__=='__main__': main()
