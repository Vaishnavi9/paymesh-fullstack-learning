"""Render the Merchant teaching diagrams; never modify application or database files."""
from pathlib import Path
from html import escape
import sys
import json
import textwrap

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'schema-mapping'))
from build_gateway_diagrams import Diagram

LESSONS = [
    dict(slug='01-persistence-context', title='Persistence context',
         subtitle='A mapping describes a class. A persistence context tracks particular objects.',
         cards=[('Your Java code', ['Calls new Merchant(...)', 'Creates DEMO01 with a UUID']),
                ('New Merchant object', ['Lives in Java memory', 'Not automatically managed']),
                ('Persistence context', ['Hibernate\'s managed objects', 'DEMO01 is not registered'])],
         arrows=['creates', 'not added'], blocked=1,
         takeaway='An ID and @Entity do not prove that an object is managed or a row is saved.',
         code=['Merchant merchant = new Merchant(id, "DEMO01", "Demo Fitness", now);',
               'entityManager.contains(merchant); // false for this newly constructed object'],
         check='Inspect contains(merchant). Constructor execution alone must not issue an INSERT.',
         script='Think of the persistence context as Hibernate\'s working set of entity objects. It keeps track of which objects it manages and their identities. Our Merchant annotation describes how the class maps to a table, but constructing a Merchant does not automatically add that object to this working set. Here, DEMO01 exists only in Java memory. Giving it a UUID does not prove that PostgreSQL has a matching row. EntityManager is the API we use to interact with the context. Its contains method checks whether this exact object is managed. The context is also called the first-level cache. It is separate from Spring\'s application context and from PostgreSQL itself.'),
    dict(slug='02-persist', title='persist: make a new entity managed',
         subtitle='Illustrative creation flow inside an active JPA transaction; the application supplies the UUID.',
         cards=[('Before persist', ['DEMO01 is a new object', 'contains returns false']),
                ('After persist', ['The same object is managed', 'contains returns true']),
                ('PostgreSQL transaction', ['An INSERT is required', 'It is not committed yet'])],
         arrows=['persist()', 'flush'],
         takeaway='persist registers the new entity. INSERT timing can vary. It does not commit.',
         code=['entityManager.persist(merchant);', 'entityManager.contains(merchant); // true after successful persist'],
         check='Compare contains before and after. Inspect SQL rather than assuming when INSERT occurs.',
         script='Persist tells Hibernate to manage a new Merchant and make it persistent. After a successful persist call, this same Java object belongs to the persistence context. Persist returns void; it does not give us a saved copy. Hibernate must arrange an INSERT, but we should inspect the SQL rather than assume that the INSERT always happens at this exact line. Flushing and identifier generation can affect timing. Most importantly, persist does not commit the database transaction. A later rollback can still leave no DEMO01 row. We use persist for new entities; it is not a general command for reattaching detached objects.'),
    dict(slug='03-dirty-checking', title='Dirty checking: detect a managed change',
         subtitle='Proposed rename example: M1 starts as North Fitness. The rename method is a later exercise.',
         cards=[('Load M1', ['Merchant is managed', 'Loaded name: North Fitness']),
                ('Change Java state', ['Call rename(...)', 'New name: North Fitness Plus']),
                ('Flush changes', ['Hibernate detects the change', 'Executes an UPDATE'])],
         arrows=['rename()', 'checks state'],
         takeaway='A managed entity can be updated without another save call. Commit is still required.',
         code=['Merchant merchant = entityManager.find(Merchant.class, id);',
               'merchant.rename("North Fitness Plus"); // proposed domain method',
               'entityManager.flush();'],
         check='Run inside a transaction. Observe UPDATE SQL, then verify the committed name independently.',
         script='Once Hibernate manages M1, changing a mapped field can become a database update. In this example, we propose a rename method that changes displayName. Hibernate detects that the managed state has changed when it synchronises the context. A common mechanism compares current values with previously recorded state; enhanced dirty tracking is another implementation technique. It is not a background thread watching every assignment. We do not need another save call merely to report this managed change. The UPDATE still belongs to a transaction and can be rolled back. Changing an ordinary unmanaged object does not give us this automatic persistence behaviour.'),
    dict(slug='04-flush', title='flush: send pending changes as SQL',
         subtitle='The SQL executes within the current transaction. Synchronising is different from committing.',
         cards=[('Persistence context', ['New or changed entities', 'Pending database work']),
                ('Hibernate flush', ['Checks managed changes', 'Executes INSERT / UPDATE / DELETE']),
                ('Open database transaction', ['SQL has executed', 'Commit or rollback is still possible'])],
         arrows=['flush()', 'executes SQL'],
         takeaway='Flush can succeed and the transaction can still roll back later.',
         code=['entityManager.persist(merchant);', 'entityManager.flush(); // synchronises; does not commit'],
         check='Observe INSERT SQL, then deliberately roll back and query from a fresh transaction.',
         script='Flush synchronises pending entity changes with PostgreSQL. Hibernate checks the context and executes the necessary SQL in the current transaction. A duplicate merchant code may therefore cause an error during flush. However, some database checks can still be deferred until commit, so a successful flush is not proof that commit will succeed. Flushing does not clear the persistence context, and it does not make the transaction permanent. Hibernate normally flushes before commit and may flush before relevant queries under AUTO mode. Explicit flush is useful when our experiment needs to expose SQL or a database error at a specific point.'),
    dict(slug='05-commit', title='commit: complete the database transaction',
         subtitle='Example: an outermost Spring-managed @Transactional service call with default REQUIRED propagation.',
         cards=[('Service work completes', ['Merchant is ready to save', 'Pending changes may remain']),
                ('Transaction completion', ['Flushes pending changes', 'Commits the database transaction']),
                ('PostgreSQL confirms commit', ['DEMO01 is committed', 'Fresh readers can observe it'])],
         arrows=['returns', 'commits'],
         takeaway='Returning from the method body is not the same as successfully completing commit.',
         code=['@Transactional', 'public void createMerchant(...) {', '    entityManager.persist(merchant);', '} // Spring completes the outermost transaction after this body'],
         check='After the HTTP call completes successfully, read DEMO01 from a fresh database transaction.',
         script='Commit completes the database transaction. In an outermost Spring-managed transactional service call, the method body can finish before Spring has successfully committed. Spring\'s transaction infrastructure coordinates flushing and transaction completion. If the method joined an existing outer transaction, returning from this inner method does not commit that outer transaction. Once PostgreSQL confirms commit, the change is committed. A fresh read can observe it, while an already-running snapshot or a stale application cache may still show older data. Commit is the point we distinguish from merely seeing an INSERT in the logs. A later failure cannot roll back an already committed transaction.'),
    dict(slug='06-rollback', title='rollback: discard this transaction\'s database changes',
         subtitle='Deliberate failure after flush: DEMO01 was absent before this transaction.',
         cards=[('INSERT has executed', ['DEMO01 is uncommitted', 'The transaction is still open']),
                ('Failure reaches Spring', ['Runtime exception escapes', 'Transaction is rolled back']),
                ('Fresh database read', ['No committed DEMO01 row', 'Java memory is not rewound'])],
         arrows=['throws', 'rolls back'],
         takeaway='Rollback undoes database work in this transaction, not every side effect in the program.',
         code=['entityManager.persist(merchant);', 'entityManager.flush();',
               'throw new IllegalStateException("Demonstrate rollback");'],
         check='Use a fresh code and UUID. Verify the row is absent using a separate transaction.',
         script='Here we deliberately fail after the INSERT has been flushed. With the default Spring rollback rules, an uncaught runtime exception crossing the transactional boundary triggers rollback. PostgreSQL discards this transaction\'s changes, so a fresh read should not find DEMO01. Our Java variable can still exist and contain values; rollback does not undo ordinary Java assignments. We should not treat those in-memory values as proof of database state. Rollback also does not unsend an email or retract a Kafka message. Checked exceptions and caught exceptions need separate attention because they do not all produce the same Spring rollback behaviour. We will verify the result independently.'),
    dict(slug='07-first-level-cache', title='First-level cache: one context, one managed identity',
         subtitle='Two primary-key lookups in the same persistence context; no clear, detach or refresh between them.',
         cards=[('First find(M1)', ['M1 is not yet managed', 'Load the Merchant state']),
                ('Persistence context', ['M1 maps to object A', 'Keeps the managed instance']),
                ('Second find(M1)', ['Returns object A again', 'No second SELECT for this lookup'])],
         arrows=['registers A', 'reuses A'],
         takeaway='The same Java object is reused within this context. This is not a global application cache.',
         code=['Merchant a = entityManager.find(Merchant.class, id);',
               'Merchant b = entityManager.find(Merchant.class, id);',
               'System.out.println(a == b); // true in this experiment'],
         check='With second-level caching disabled, count the SELECTs and inspect a == b in one transaction.',
         script='The first-level cache is the persistence context itself. When we load M1, Hibernate associates its identity with one managed Java object. A second ordinary find for that same identity in the same context returns the same object. In this experiment, a equals b by reference, and the second lookup does not need another SELECT. This does not mean every JPQL query is cached or that every HTTP request shares these objects. A different context has its own managed instances. Long-lived contexts can retain many objects and stale state. Clearing or closing the context removes its managed references; it does not delete the database rows.'),
    dict(slug='08-second-level-cache', title='Second-level cache: reuse entity state across contexts',
         subtitle='Optional configuration; not established by adding @Entity or the JPA starter.',
         cards=[('Context A', ['Loads M1 as object A', 'Eligible state may be cached']),
                ('Shared cache region', ['Stores Merchant state', 'M1: North Fitness, ACTIVE']),
                ('Context B', ['Can load cached M1 state', 'Creates its own object B'])],
         arrows=['caches state', 'loads state'],
         takeaway='Sharing cached state does not mean sharing the same mutable Java object across requests.',
         code=['Context A: find Merchant M1; close the context.',
               'Context B: find Merchant M1 using an eligible second-level cache entry.',
               '// Conceptual flow: provider and entity caching must be configured first.'],
         check='Use two contexts. Inspect cache hits and SQL count; also test a change made outside Hibernate.',
         script='The second-level cache can reuse entity state across persistence contexts belonging to the same Hibernate factory. It is optional and requires a cache provider and suitable configuration. Context A can load M1 and make its state available to the cache. Context B can later use eligible cached state and create its own managed object. The contexts do not share one ordinary mutable Merchant instance. Changes made directly in PostgreSQL or by another application may leave cached state stale unless we handle invalidation or expiry. We therefore choose a consistency policy and measure the benefit. A cache is not automatically shared between application instances merely because they use the same database.'),
    dict(slug='09-query-cache', title='Query cache: reuse the result of a query',
         subtitle='Separate from primary-key identity reuse. Explicit query caching must be configured and enabled.',
         cards=[('A query and its inputs', ['Status filter: ACTIVE', 'Sort and page are part of the request']),
                ('Query-result cache', ['Looks up a matching valid entry', 'Hit: result can be reused']),
                ('Result handling', ['Miss: execute the query', 'Entity loading may still require work'])],
         arrows=['looks up', 'hit or miss'],
         takeaway='A cached entity does not automatically cache every search that could return it.',
         code=['select m from Merchant m', 'where m.status = :status', 'order by m.merchantCode'],
         check='Run the identical cacheable query twice; inspect query-cache hits and all SQL executed.',
         script='The query cache answers a different question from the first-level cache. Instead of asking whether M1 is already managed, it asks whether a valid result is cached for this query and its inputs. A filter for ACTIVE merchants is different from a filter for PAUSED merchants, and pagination also matters. We must enable query caching deliberately and mark the relevant query as cacheable. A hit does not justify promising that no further database work is needed: entity loading and cache layout can matter. Updates can invalidate results, and external writes need a consistency strategy. We will measure hits, misses and total SQL before deciding that caching improves this endpoint.')
]

def wrapped(s, width=31):
    return textwrap.wrap(s, width=width, break_long_words=False, break_on_hyphens=False)

def render(lesson, n):
    d = Diagram(f'{n:02d}  |  {lesson["title"]}', lesson['subtitle'], w=1920, h=1230)
    xs = [64, 728, 1392]
    for x, (title, lines) in zip(xs, lesson['cards']):
        d.rect(x, 235, 464, 350)
        y = 264
        for line in wrapped(title, 24):
            d.text(x+22, y, line, 31, True); y += 39
        d.line(x, 353, x+464, 353)
        y=384
        for line in lines:
            for part in wrapped(line, 27):
                d.text(x+22, y, part, 28); y+=38
            y+=18
    for i,label in enumerate(lesson['arrows']):
        left, right = xs[i]+464, xs[i+1]
        y=437
        if lesson.get('blocked') == i:
            for a in range(left+10, right-8, 18):d.line(a,y,min(a+8,right-8),y,2)
            mid=(left+right)/2
            d.line(mid-12,y-12,mid+12,y+12,4); d.line(mid-12,y+12,mid+12,y-12,4)
        else:
            d.line(left+12,y,right-12,y,3)
            d.line(right-25,y-10,right-12,y,3);d.line(right-25,y+10,right-12,y,3)
        for j,part in enumerate(wrapped(label, 14)):
            d.text(left+22,370+j*29,part,23,True)
    d.rect(64,630,1792,116)
    y=655
    for part in wrapped(lesson['takeaway'], 100):d.text(88,y,part,31,True);y+=40
    d.text(64,790,'CODE / EXPERIMENT',24,True)
    for j,line in enumerate(lesson['code']):d.text(64,837+j*37,line,27)
    d.text(64,1015,'HOW WE WILL VERIFY IT',24,True)
    for j,line in enumerate(wrapped(lesson['check'],112)):d.text(64,1057+j*35,line,26)
    d.line(64,1155,1856,1155)
    d.text(64,1181,'Merchant learning series | Illustrative behaviour; these experiments have not been run.',22)
    (ROOT/(lesson['slug']+'.svg')).write_text(''.join(d.s)+'</svg>')
    d.img.save(ROOT/(lesson['slug']+'.png'),dpi=(160,160))

def main():
    for n,lesson in enumerate(LESSONS,1):render(lesson,n)
    doc=['# Merchant persistence context: recording scripts',
         'These are conceptual lessons using the Merchant mapping. No application code, cache provider or database settings are changed by generating these files.',
         'Use one lesson at a time. M1 means merchant_code M1; the actual entity key is UUID 00000000-0000-0000-0000-000000000001. DEMO01 is a proposed new, disposable merchant, not a verified existing row.',
         'Code is illustrative and belongs inside appropriately configured service methods. `rename` is a proposed domain method, not a method demonstrated in the current Merchant class. Explicit EntityTransaction.commit() is not used inside a Spring-managed transaction.',
         'Caching diagrams describe optional configurations, not verified settings in this application. After recording a prediction, execute the exercise and record actual evidence separately.']
    for n,l in enumerate(LESSONS,1):
        doc.extend([f'## {n}. {l["title"]}',f'![{l["title"]}]({l["slug"]}.png)',
                    '### Spoken script',l['script'],'### Illustration','```java','\n'.join(l['code']),'```',
                    '### Verification to perform',l['check']])
    doc.extend(['## Official references',
                '- https://jakarta.ee/specifications/persistence/3.2/apidocs/jakarta.persistence/jakarta/persistence/EntityManager.html',
                '- https://jakarta.ee/specifications/persistence/3.2/apidocs/jakarta.persistence/jakarta/persistence/EntityTransaction.html',
                '- https://docs.hibernate.org/orm/7.1/introduction/html_single/',
                '- https://docs.hibernate.org/orm/7.1/javadocs/org/hibernate/Session.html',
                '- https://docs.hibernate.org/orm/7.1/javadocs/org/hibernate/Cache.html',
                '- https://docs.hibernate.org/orm/current/userguide/html_single/#caching',
                '- https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html',
                '- https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/rolling-back.html',
                '- https://www.postgresql.org/docs/17/tutorial-transactions.html',
                'References establish general behaviour. They do not identify the resolved dependency versions or demonstrate a test run in this project.'])
    (ROOT/'RECORDING-SCRIPTS.md').write_text('\n\n'.join(doc)+'\n')
    sections=[]
    for n,l in enumerate(LESSONS,1):
        sections.append(f'<section id="lesson-{n}"><h2>{n}. {escape(l["title"])}</h2><img src="{l["slug"]}.png" alt="{escape(l["title"])}"><p><a href="{l["slug"]}.png" download>PNG</a> · <a href="{l["slug"]}.svg" download>SVG</a></p><h3>Spoken script</h3><p>{escape(l["script"])}</p><h3>Verification to perform</h3><p>{escape(l["check"])}</p></section>')
    nav=' '.join(f'<a href="#lesson-{i}">{i}</a>' for i in range(1,len(LESSONS)+1))
    html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Merchant persistence lessons</title><style>body{font:19px/1.65 system-ui;background:white;color:#111;max-width:1280px;margin:auto;padding:32px}img{width:100%;height:auto;border:1px solid #ddd}section{padding:32px 0;border-bottom:2px solid}p{max-width:980px}a{color:inherit}nav a{display:inline-block;margin-right:20px}h2{font-size:30px}@media print{section{break-before:page}nav{display:none}}</style><h1>Merchant: persistence, transactions and caches</h1><p>One concept per diagram. These are illustrations; verification steps have not been executed.</p><nav>'+nav+'</nav>'+''.join(sections)+'</html>'
    (ROOT/'index.html').write_text(html)
    (ROOT/'manifest.json').write_text(json.dumps([{'title':x['title'],'file':x['slug']} for x in LESSONS],indent=2)+'\n')
    print(f'Rendered {len(LESSONS)} PNG/SVG pairs and recording scripts.')

if __name__=='__main__':main()
