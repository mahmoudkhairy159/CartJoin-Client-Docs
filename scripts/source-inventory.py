import argparse
from datetime import datetime, timezone
from pathlib import Path
import re,json,subprocess,hashlib,sys
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT.parent;BACK=BASE/'CartJoin-Backend'
FEATURE_MODULES={
'marketplace-operations':['MarketplaceOps'],'subscriptions':['Subscription'],'merchant-onboarding':['Subscription'],'access':['Auth'],'team':['Admin','TenantAdmin','VendorAdmin'],'tenants':['Tenant'],'vendors':['Vendor'],'vendor-profile':['Vendor'],
'customers':['User'],'categories':['Category'],'brands':['Brand'],'products':['Product'],'attributes':['Product'],
'pricing':['Pricing','PriceList'],'inventory':['Inventory'],'search':['Search','RecommendationEngine'],'wishlist':['Wishlist'],'cart':['Cart'],
'checkout':['Invoice'],'orders':['Order'],'invoices':['Invoice'],'payments':['Payment'],'refunds':['Refund'],'returns':['OrderReturn'],
'shipping':['Shipping'],'packing':['Shipping'],'shipping-providers':['ShippingProvider'],'coupons':['Coupon'],'promotions':['Promotion'],'flash-sales':['FlashSale'],
'gift-cards':['GiftCard'],'loyalty':['Loyalty'],'wallet':['Wallet'],'commission':['Commission'],'settlements':['SettlementPayout'],
'tax-currency':['Tax','Currency'],'cms':['Cms'],'banners':['Banner'],'storefront':['Storefront'],'seo':['Seo'],'reviews':['Review'],
'support':['SupportTicket','Faqs'],'notifications':['Notification'],'dashboards':['Dashboard'],'reports':['Reports','Core'],
'audit':['AuditLog'],'webhooks':['Webhook'],'settings':['Settings','Core','Area'],
'global-discovery':['Storefront'],'cross-store-purchases':['Storefront','Order'],'marketing-consent':['Notification'],
'global-customer-account':['Auth','User'],'cart-recovery':['Cart','Notification','Inventory','Order'],
'review-reminders':['Review','Notification'],
'customer-cohorts':['Reports','User','Cart','Order','Payment','Invoice'],
'shopping-funnel':['Storefront','Cart','Invoice','Order','Payment','Reports'],
'merchant-lifecycle':['Reports','Tenant','Vendor','Auth','Subscription','Product','Payment','Order','SettlementPayout','Commission','Refund'],
'order-operations':['Reports','Order','Invoice','MarketplaceOps','Shipping','Payment','Cart']}
MAP={}
def assign(feature,paths):
    for p in paths.split():MAP[p]=feature
assign('marketplace-operations','marketplace-operations');assign('subscriptions','subscription subscription-plans');assign('merchant-onboarding','merchant-applications');assign('access','auth profile');assign('team','admins roles tenant-admins tenant-roles vendor-admins vendor-roles vendor-staff')
assign('tenants','tenants tenant-branches my-store');assign('vendors','vendors tenant-vendors workspace-terms');assign('vendor-profile','vendor-profile')
assign('customers','users user-groups');assign('products','products');assign('attributes','attributes');assign('categories','categories');assign('brands','brands')
assign('pricing','product-prices price-lists');assign('tax-currency','taxes currencies');assign('inventory','inventory inventory/balances')
assign('orders','orders');assign('invoices','invoices invoice-sequences');assign('payments','payments payment-gateways');assign('refunds','refunds');assign('returns','returns')
assign('shipping','shipping shipping-zones shipping-methods shipping-rates shipments shipping-rate-quotes');assign('shipping-providers','shipping-providers')
assign('packing','fulfillment/orders/:id')
assign('coupons','coupons');assign('promotions','promotions');assign('flash-sales','flash-sales flash');assign('search','recommendations search-query-log shop')
assign('gift-cards','gift-cards gift-card-policies');assign('loyalty','loyalty');assign('wallet','wallet');assign('commission','commissions commission-rules commission-adjustments')
assign('settlements','settlements payouts settlement-settings');assign('cms','cms cms/pages cms/content-blocks cms/navigation-menus journal pages/:slug page/:slug')
assign('banners','banners');assign('storefront','storefront storefront-settings maintenance');assign('seo','seo');assign('reviews','reviews questions review-settings')
assign('support','support-tickets faqs faq-categories');assign('notifications','notifications');assign('dashboards','dashboard account')
assign('reports','reports jobs');assign('audit','audit-logs');assign('settings','configs tags colors platform-settings feature-flags feature-releases settings reference-data geo store-configuration')
assign('products','product/:slug');assign('vendors','vendor');assign('tenants','branches');assign('cart','cart');assign('checkout','checkout');assign('shipping','track track/:orderNo')
assign('wishlist','wishlist');assign('support','support');assign('webhooks','webhooks')
assign('global-discovery','discovery');assign('cart-recovery','cart-recovery');assign('settings','feature-policies')
assign('review-reminders','review-reminders')
assign('settings','settings-overview')
assign('payments','marketplace-operations/reconciliation/payment/:id')
assign('refunds','marketplace-operations/reconciliation/refund/:id')
assign('settlements','settlement-exceptions settlement-payment-evidence')
assign('pricing','price-list-agreements')
assign('support','faqs/:id')
assign('flash-sales','flash/:slug')
assign('checkout','order-drafts/:id')
assign('cms','preview/cms-editor preview/cms/:token')
SPECIAL={'forbidden':'Access error screen','**':'Not-found fallback','dev/style-guide':'Development-only visual reference'}
SURFACES={'admin':'CartJoin-Admin-Dashboard-Frontend','tenant':'CartJoin-Tenant-Dashboard-Frontend','vendor':'CartJoin-Vendor-Dashboard-Frontend','customer':'CartJoin-Storefront-Frontend'}
def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args],text=True,encoding='utf-8').strip()
def clean(s):return re.sub(r'/\*.*?\*/|(?m:^[ \t]*//[^\r\n]*$)','',s,flags=re.S)

def backend_routes(source):
    methods = r"get|post|put|patch|delete"
    yield from re.findall(r"Route::(" + methods + r")\(\s*'([^']+)'\s*,\s*\[\s*(\w+)::class\s*,\s*'([^']+)'", source)
    groups = re.finditer(
        r"^(?P<indent>[ \t]*)Route::controller\((?P<controller>\w+)::class\)"
        r"(?:->prefix\('(?P<prefix>[^']+)'\))?(?:->name\('[^']+'\))?"
        r"->group\([^{]+\{(?P<body>.*?)^(?P=indent)\}\);",
        source, flags=re.M | re.S,
    )
    for group in groups:
        prefix = '/' + group['prefix'].strip('/') if group['prefix'] else ''
        for method, uri, action in re.findall(r"Route::(" + methods + r")\(\s*'([^']+)'\s*,\s*'([^']+)'", group['body']):
            yield method, (prefix + '/' + uri.lstrip('/')).rstrip('/') or '/', group['controller'], action

def webhook_request_fields(source):
    rules = source.split('function rules(): array', 1)[-1].split('\n    }', 1)[0]
    keys = re.findall(r"['\"]([\w.*]+)['\"]\s*=>\s*\[(?!\s*['\"]prohibited['\"])", rules)
    return list(dict.fromkeys(keys))

def sibling(name):
    # Inventory keys are the published repository names, independent of local folder names.
    candidates = [BASE / name]
    if name == SURFACES['customer']:
        candidates.append(BASE / 'CartJoin-Customer-Frontend')
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    raise FileNotFoundError('Missing sibling checkout. Expected ' + ' or '.join(map(str, candidates)))


def route_paths(source):
    matches = re.finditer(r"""\bpath\s*:\s*(['"])(.*?)\1""", clean(source))
    return list(dict.fromkeys(match[2] for match in matches))


def frontend_routes(surface, name):
    repo = sibling(name)
    root = repo / 'src/app/app.routes.ts'
    raw = root.read_text(encoding='utf-8')
    paths = [path for path in route_paths(raw) if path]
    if not paths:
        raise ValueError(f'No entry paths found in {root}')
    records = []
    for path in paths:
        if path not in MAP and path not in SPECIAL:
            raise ValueError(f'Unmapped route {surface}: {path}')
        records.append({'path': '/' + path, 'feature': MAP.get(path), 'special': SPECIAL.get(path)})

    routefiles = {
        path.relative_to(repo).as_posix(): route_paths(path.read_text(encoding='utf-8'))
        for path in sorted((repo / 'src/app/features').rglob('*.routes.ts'))
        if not path.name.endswith('.spec.ts')
    }
    if surface == 'customer':
        account = routefiles.get('src/app/features/account/account.routes.ts', [])
        if not any(account):
            raise ValueError(f'No customer account routes found in {repo}')
        for path in account:
            if not path:
                continue
            feature = MAP.get(path.split('/')[0])
            if not feature:
                raise ValueError(f'Unmapped account route: {path}')
            records.append({'path': '/account/' + path, 'feature': feature, 'special': None})
    return {
        'repository': name,
        'root_routes': records,
        'child_route_files': routefiles,
        'route_source_sha256': hashlib.sha256(raw.encode()).hexdigest(),
    }


def collect_backend_sources(inventory):
    for feature,modules in FEATURE_MODULES.items():
        sources=[];routes=[];fields=[];enums=[]
        for module in modules:
            folder=BACK/'Modules'/module
            for p in sorted((folder/'routes').glob('*.php')):
                s=clean(p.read_text(encoding='utf-8-sig'))
                for method,uri,ctrl,action in backend_routes(s):
                    routes.append({'module':module,'file':str(p.relative_to(BACK)).replace('\\','/'),'method':method.upper(),'uri':uri,'controller':ctrl,'action':action})
                sources.append(str(p.relative_to(BACK)).replace('\\','/'))
            for p in sorted((folder/'App/Http/Requests').rglob('*.php')):
                s=p.read_text(encoding='utf-8-sig')
                names=list(dict.fromkeys(re.findall(r"['\"]([\w.*]+)['\"]\s*=>",s)))
                if module == "Webhook": names=webhook_request_fields(s)
                if names:fields.append({'file':str(p.relative_to(BACK)).replace('\\','/'),'fields':names})
            for p in sorted((folder/'App/Enums').glob('*.php')):
                cases=re.findall(r'case\s+(\w+)\s*=\s*([^;]+);',p.read_text(encoding='utf-8-sig'))
                if cases:enums.append({'file':str(p.relative_to(BACK)).replace('\\','/'),'cases':dict(cases)})
        inventory['features'][feature]={'modules':modules,'route_sources':sources,'explicit_backend_routes':routes,'request_fields':fields,'enums':enums}


def putpage(lang,slug,title,desc,body):
    p=ROOT/'content/docs'/lang/(slug+'.mdx');p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text('---\n'+f'title: {json.dumps(title,ensure_ascii=False)}\ndescription: {json.dumps(desc,ensure_ascii=False)}\n---\n\n'+body+'\n',encoding='utf-8')


def write_guides(inventory):
    for lang in ['en','ar']:
        a=lang=='ar'
        for surface,s in inventory['surfaces'].items():
            p=ROOT/'content/docs'/lang/'roles'/(surface+'.mdx');text=p.read_text(encoding='utf-8')
            rows=['| '+('مسار الواجهة | الدليل |' if a else 'Frontend path | Feature guide |'),'|---|---|']
            for r in s['root_routes']:
                target=f"[{'شرح الخاصية' if a else r['feature']}](../features/{r['feature']})" if r['feature'] else (r['special'] or '')
                rows.append(f"| `{r['path']}` | {target} |")
            table='\n'.join(rows)
            text=re.sub(re.escape('{/* ROUTE_MAP */}')+'.*?'+re.escape('{/* /ROUTE_MAP */}'),'{/* ROUTE_MAP */}\n'+table+'\n{/* /ROUTE_MAP */}',text,flags=re.S) if '{/* /ROUTE_MAP */}' in text else text.replace('{/* ROUTE_MAP */}','{/* ROUTE_MAP */}\n'+table+'\n{/* /ROUTE_MAP */}')
            p.write_text(text,encoding='utf-8')
        evidence=('## طريقة القراءة\n\nالأدلة التالية مستخرجة من المصدر المحلي وليست نتائج اختبار قبول. المسار أدناه جزء من ملف توجيه الوحدة، وقد يضاف له بادئ ومجموعة ومحدد صلاحية. أسماء الحقول لا تعني أن كل حقل مطلوب أو قابل للتعديل؛ تحكمها قواعد النموذج والسياق. لا تعرض القائمة أسراراً أو قيماً للبيئة.\n\n' if a else '## How to read this evidence\n\nThe following is extracted from local source, not acceptance-test results. Backend URI fragments may inherit prefixes, route groups and permissions. A field name does not imply that it is required or editable; its Form Request and context define that. The inventory excludes environment values and credentials.\n\n')
        evidence+='| Repository | Commit | Local changes present |\n|---|---|---|\n'
        for repo,state in inventory['repositories'].items():evidence+=f"| `{repo}` | `{state['commit'][:12]}` | {'Yes' if state['dirty'] else 'No'} |\n"
        evidence+='\n'+('## دليل كل خاصية\n\n' if a else '## Per-feature source trail\n\n')
        for f,d in inventory['features'].items():
            feature_path=ROOT/'content/docs'/lang/'features'/(f+'.mdx')
            feature_text=feature_path.read_text(encoding='utf-8')
            screen_block=('## مواضع الخاصية في الواجهات\n\nوجود المسار يثبت التنقل ولا يمنح كل الإجراءات. قد توجد وظائف إضافية داخل تفاصيل سجل مرتبط.\n\n' if a else '## Where this feature appears\n\nA route proves navigation, not permission to perform every action. Related-record detail tabs can expose additional entry points.\n\n')
            screen_block+='| Dashboard | Frontend entry paths |\n|---|---|\n'
            for surface,surface_data in inventory['surfaces'].items():
                paths=[r['path'] for r in surface_data['root_routes'] if r['feature']==f]
                if paths:screen_block+=f"| [{surface}](../roles/{surface}) | "+', '.join('`'+p+'`' for p in paths)+' |\n'
            if f=='wishlist':screen_block+='\n'+('يمكن الوصول من أدوات المنتج وقائمة المفضلة بحساب العميل.' if a else 'Also reached from product wishlist controls and the customer account navigation.')+'\n'
            screen_block+='\n'+('[المسارات والحقول والحالات من المصدر](../evidence/'+f+')' if a else '[Exact route, field and enum source trail](../evidence/'+f+')')+'\n'
            marker='{/* SCREEN_MAP */}';end='{/* /SCREEN_MAP */}'
            if marker in feature_text:feature_text=re.sub(re.escape(marker)+'.*?'+re.escape(end),marker+'\n'+screen_block+end,feature_text,flags=re.S)
            else:feature_text+='\n'+marker+'\n'+screen_block+end+'\n'
            feature_path.write_text(feature_text,encoding='utf-8')
            evidence+=f"- [{f}](evidence/{f}): "+', '.join('`Modules/'+m+'`' for m in d['modules'])+f" · {len(d['explicit_backend_routes'])} explicit route declarations\n"
            b=('## المراجع\n\n' if a else '## Source locations\n\n')+'\n'.join('- `'+s+'`' for s in d['route_sources'])
            b+='\n\n'+('## مسارات الخادم المستخرجة\n\n' if a else '## Extracted explicit backend routes\n\n')
            b+='| Module | Surface file | Method | URI fragment | Action |\n|---|---|---|---|---|\n'
            for r in d['explicit_backend_routes']:b+=f"| {r['module']} | `{Path(r['file']).name}` | {r['method']} | `{r['uri']}` | `{r['action']}` |\n"
            if not d['explicit_backend_routes']:b+='\nNo explicit controller-array route declarations were extracted. Inspect the source for grouped/helper/resource routes.\n'
            b+='\n'+('## حقول النماذج\n\n' if a else '## Form-request field names\n\n')
            for field in d['request_fields']:b+='- `'+field['file']+'`: '+', '.join('`'+n+'`' for n in field['fields'])+'\n'
            b+='\n'+('## قيم الحالات من المصدر\n\n' if a else '## Enum values in source\n\n')
            for enum in d['enums']:b+='- `'+enum['file']+'`: '+', '.join('`'+k+' = '+v.replace('|',' / ')+'`' for k,v in enum['cases'].items())+'\n'
            b+='\n'+('[العودة للأدلة](../evidence) · [شرح الخاصية](../features/'+f+')' if a else '[Back to evidence](../evidence) · [Business guide](../features/'+f+')')
            # Evidence is one level deeper than its parent; use explicit language-root URLs.
            b=b.replace('(../evidence)',f'(/{lang}/evidence)').replace('(../features/',f'(/{lang}/features/')
            putpage(lang,'evidence/'+f,('أدلة المصدر: ' if a else 'Source evidence: ')+f,'Extracted backend routes, request fields and enum values.',b)
        putpage(lang,'evidence','أدلة المصدر والإصدارات' if a else 'Source evidence and versions','Source snapshot and extracted contracts.',evidence)
        p=ROOT/'content/docs'/lang/'evidence/meta.json';p.write_text(json.dumps({'title':'مرجع المصدر' if a else 'Source appendix','defaultOpen':False,'pages':list(FEATURE_MODULES)},ensure_ascii=False,indent=2),encoding='utf-8')
        coverage=('## نطاق الإصدار\n\n44 دليلاً للخصائص وأربعة أدلة للأدوار وثلاثة مسارات رئيسية للعمل بكل لغة، مع مرجع مصدر مفصل. تعتمد خريطة التنقل على ملفات الواجهات الأربع، بينما تستند قواعد العمل إلى الوثائق والخدمات والتحقق المحدد من المصدر.\n\n' if a else '## Edition scope\n\n44 feature guides, four role handbooks and three main business workflows in each language, with detailed source appendices. Navigation coverage comes from all four frontend route trees. Business guidance uses module documents and targeted source review of services, routes and constraints.\n\n')
        coverage+='| Surface | Mapped route entries | Child route files inspected by extraction |\n|---|---|---|\n'
        for s,d in inventory['surfaces'].items():coverage+=f"| [{s}](roles/{s}) | {len(d['root_routes'])} | {len(d['child_route_files'])} |\n"
        coverage+=('\n## ما تم التحقق منه\n\n- استخراج مسارات الواجهات وربط كل مدخل بدليل أو شاشة خطأ/تطوير مصنفة.\n- مراجعة وحدة الفاتورة والشراء والطلب وقواعد المخزون والدفع والاسترداد وعدة ضوابط مالية.\n- دخول حسابات العرض وملاحظة شاشات مختارة والتقاط صور فعلية.\n\n## حدود وملاحظات\n\n- لم تنفذ عمليات شراء أو دفع أو تحويل أو تعديل بيانات عمل لجمع الصور.\n- لم تشغل اختبارات تطبيقات كارت جوين؛ فحص الدليل وبناؤه منفصلان عنها.\n- لا يثبت وجود مسار اكتمال منطق الميزة. بعض التسعير والعروض محدودة، والتوصيات المتقدمة مؤجلة.\n- تحتوي وثائق الخادم على فقرات قديمة متعارضة بشأن الجاهزية، لذلك لم تعتمد عبارة «كل الوحدات مكتملة».\n- تدفق العميل الحالي مبني على الفواتير؛ لفظ «الطلبات» في بعض الروابط يعرض مشتريات الفاتورة.\n- عبارات الصفحة الرئيسية بشأن الإرجاع والشحن وطرق الدفع أمثلة عرض، ولا تستبدل إعدادات كل متجر.\n- مراجعة المصدر لا تثبت تطابق الإصدار المنشور مع الشيفرة المحلية؛ الصور تعكس ما ظهر في تاريخها.\n\n' if a else '\n## What was checked\n\n- Extracted frontend routes and mapped every entry to a guide or classified error/developer screen.\n- Reviewed checkout/invoice/order ownership and inventory, payment, refund and selected finance constraints.\n- Signed into demo accounts and observed selected screens with real screenshots.\n\n## Limits and known gaps\n\n- No purchases, payments, transfers or business-record changes were performed to collect screenshots.\n- CartJoin application test suites were not run. Documentation checks/builds are separate.\n- A route is not proof of a complete feature. General Pricing and Promotion remain thin in the status index; advanced recommendations are deferred.\n- Backend documentation contains stale contradictory readiness paragraphs, so this guide does not assert that every module is complete.\n- The current buyer surface is invoice-based; some paths labeled orders display invoice purchases.\n- Homepage copy about return days, shipping and payment options is demo content, not a universal tenant policy.\n- Local source review does not establish that the deployed build matches the checkout. Screenshots reflect the observed deployment on their date.\n\n')
        coverage+=('[الصور](screenshots) · [أدلة المصدر](evidence)' if a else '[Screenshot provenance](screenshots) · [Source evidence](evidence)')
        putpage(lang,'coverage','تغطية الشاشات وحدود التحقق' if a else 'Dashboard coverage and verification limits','Source-based coverage with honest readiness labels.',coverage)
    print('Recorded source inventory and mapped every root route.')


def main():
    parser = argparse.ArgumentParser(description='Extract source evidence from sibling CartJoin checkouts.', allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='Compare the recorded route inventory with the checkouts and verify both languages.')
    mode.add_argument('--routes-only', action='store_true', help='Refresh frontend navigation evidence without replacing backend evidence or authored pages.')
    mode.add_argument('--inventory-only', action='store_true', help='Write the inventory JSON without rewriting guides.')
    args = parser.parse_args()
    inventory = {
        'extracted_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'verification': 'Extracted from local source. Review, runtime tests and deployment verification are separate.',
        'repositories': {}, 'surfaces': {}, 'features': {},
    }

    try:
        for surface, name in SURFACES.items():
            inventory['surfaces'][surface] = frontend_routes(surface, name)
        if args.check or args.routes_only:
            path = ROOT / 'evidence/source-inventory.json'
            recorded = json.loads(path.read_text(encoding='utf-8'))
            stale = []
            for surface, data in inventory['surfaces'].items():
                if recorded['surfaces'].get(surface) != data:
                    stale.append(surface)
                for route in data['root_routes']:
                    if route['feature']:
                        for lang in ('en', 'ar'):
                            guide = ROOT / 'content/docs' / lang / 'features' / (route['feature'] + '.mdx')
                            if not guide.is_file():
                                raise ValueError(f"Missing guide for {surface}{route['path']}: {guide}")
                print(f"{surface}: {len(data['root_routes'])} mapped entries, {len(data['child_route_files'])} child route files")
            if args.routes_only:
                recorded['surfaces'] = inventory['surfaces']
                recorded['navigation_commits'] = {
                    name: git(sibling(name), 'rev-parse', 'HEAD') for name in SURFACES.values()
                }
                path.write_text(json.dumps(recorded, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            elif stale:
                raise ValueError(f"Navigation inventory differs for {', '.join(stale)}. Review the changes and run --routes-only.")
            return

        for name in ['CartJoin-Backend', *SURFACES.values(), 'CartJoin-Platform-Frontend']:
            repo = sibling(name)
            inventory['repositories'][name] = {
                'commit': git(repo, 'rev-parse', 'HEAD'),
                'branch': git(repo, 'branch', '--show-current'),
                'dirty': bool(git(repo, 'status', '--porcelain')),
            }
    except (OSError, ValueError) as error:
        parser.error(str(error))

    collect_backend_sources(inventory)
    (ROOT/'evidence').mkdir(exist_ok=True)
    (ROOT/'evidence/source-inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

    if args.inventory_only:
        print('Updated source inventory without rewriting authored guides.')
        return
    write_guides(inventory)


if __name__ == '__main__':
    sys.exit(main())
