from catalog import catalog,ENDPOINTS
def search(query='',category='actions',country='',offset=0,limit=30):
    if category not in ENDPOINTS or not isinstance(query,str) or not isinstance(country,str) or len(query)>100 or len(country)>100 or not isinstance(offset,int) or offset<0 or offset>1000000 or not isinstance(limit,int) or not 1<=limit<=50:
        raise ValueError('Invalid search')
    data=catalog(category)
    q=query.casefold().strip()
    nation=country.casefold().strip()
    rows=[r for r in data.get('instruments',[]) if (not nation or nation==r.get('country','').casefold()) and (not q or q in ' '.join(r.get(k,'') for k in ('symbol','name','exchange','country')).casefold())]
    rows.sort(key=lambda r:(r.get('symbol','').casefold()!=q,r.get('symbol',''),r.get('exchange','')))
    return {'status':data.get('status'),'category':category,'total':len(rows),'offset':offset,'items':rows[offset:offset+limit],'quotes_included':False,'retrieved_at':data.get('retrieved_at')}
