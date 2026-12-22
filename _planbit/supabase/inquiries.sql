-- 플랜빗 문의 폼 저장소.
-- 표는 API에 공개되지 않는 planbit 스키마에 두고, 바깥에서는 아래 함수로 저장만 할 수 있다.
-- 조회와 삭제는 Supabase 대시보드(Table Editor > schema: planbit)에서 한다.

create schema if not exists planbit;
revoke all on schema planbit from public, anon, authenticated;

create table planbit.inquiries (
  id            bigint generated always as identity primary key,
  receipt       text not null unique,
  submission_id uuid not null unique,
  created_at    timestamptz not null default now(),
  status        text not null default '새 문의',
  lang          text not null check (lang in ('ko', 'ja')),
  wedding_date  date,
  wedding_when  text,
  start_time    text,
  region        text,
  hall          text,
  venue_type    text,
  guests_total  text,
  guests_japan  text,
  family_korean text,
  needs         text[] not null,
  mc_language   text,
  scenes        text[] not null default '{}',
  arrival       text,
  asker_role    text,
  asker_side    text,
  consult_by    text,
  found_via     text,
  note          text,
  memo          text
);
alter table planbit.inquiries enable row level security;
revoke all on planbit.inquiries from public, anon, authenticated;
create index inquiries_created_at on planbit.inquiries (created_at);

comment on column planbit.inquiries.receipt is '고객이 채팅방에 보내는 문의 번호';
comment on column planbit.inquiries.wedding_when is '예식일이 미정일 때 고른 시기';
comment on column planbit.inquiries.status is '플랜빗이 직접 바꾸는 진행 상태';
comment on column planbit.inquiries.memo is '플랜빗 내부 메모';

-- 일본어로 낸 문의도 한국어 항목 이름으로 저장한다. 목록에 없는 값은 거절한다.
create function planbit.label(labels jsonb, code text) returns text
language plpgsql immutable set search_path = '' as $$
begin
  if code is null or code = '' then return null; end if;
  if not labels ? code then raise exception 'invalid option' using errcode = '22023'; end if;
  return labels ->> code;
end $$;

create function planbit.labels(labels jsonb, codes jsonb) returns text[]
language plpgsql immutable set search_path = '' as $$
begin
  if codes is null or jsonb_typeof(codes) <> 'array' or jsonb_array_length(codes) > 10 then
    raise exception 'invalid list' using errcode = '22023';
  end if;
  return coalesce((select array_agg(distinct planbit.label(labels, c)) from jsonb_array_elements_text(codes) c), '{}');
end $$;

create function public.submit_planbit_inquiry(payload jsonb) returns text
language plpgsql security definer set search_path = '' as $$
declare
  sid      uuid := (payload ->> 'id')::uuid;
  v_date   date := nullif(payload ->> 'date', '')::date;
  v_when   text := planbit.label('{"m3":"3개월 안","m6":"3~6개월","later":"6개월 이후","none":"전혀 미정"}', payload ->> 'period');
  v_time   text := planbit.label('{"am":"오전","noon":"12시~2시","pm":"2시~5시","eve":"저녁","tbd":"미정","other":"직접 입력"}', payload ->> 'time');
  v_needs  text[] := planbit.labels('{"mc":"한일 이중언어 사회","family":"예식 당일 가족 통역","meal":"상견례·전날 식사 통역","visit":"일본 가족 방문 일정 상담","visa":"혼인신고·결혼 비자 준비 안내","unsure":"아직 잘 모르겠어요"}', payload -> 'needs');
  v_receipt text;
  chars    constant text := '23456789ABCDEFGHJKMNPQRSTUVWXYZ';
begin
  if sid is null or octet_length(payload::text) > 8000 then
    raise exception 'invalid payload' using errcode = '22023';
  end if;

  -- 동시에 들어온 제출을 차례로 처리한다 (재전송 중복과 한도 계산)
  perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtext('planbit.inquiries'));

  -- 같은 제출을 다시 보내면 새로 저장하지 않고 원래 번호를 돌려준다
  select receipt into v_receipt from planbit.inquiries where submission_id = sid;
  if found then return v_receipt; end if;

  if (v_date is null) = (v_when is null) or cardinality(v_needs) = 0 then
    raise exception 'missing answer' using errcode = '22023';
  end if;
  if v_date < (now() at time zone 'Asia/Seoul')::date - 1 then
    raise exception 'past date' using errcode = '22023';
  end if;

  -- 스팸 방지: 전체 제출 수 한도
  if (select count(*) from planbit.inquiries where created_at > now() - interval '10 minutes') >= 20
     or (select count(*) from planbit.inquiries where created_at > now() - interval '1 day') >= 200 then
    raise exception 'too many inquiries' using errcode = '54000';
  end if;

  loop
    select 'PB-' || string_agg(substr(chars, 1 + floor(random() * length(chars))::int, 1), '')
      into v_receipt from generate_series(1, 5);
    exit when not exists (select 1 from planbit.inquiries where receipt = v_receipt);
  end loop;

  insert into planbit.inquiries (receipt, submission_id, lang, wedding_date, wedding_when, start_time, region, hall,
                                 guests_total, guests_japan, needs, scenes, note,
                                 venue_type, family_korean, mc_language, arrival, asker_role, asker_side, consult_by, found_via)
  values (
    v_receipt, sid, payload ->> 'lang', v_date, v_when,
    case when payload ->> 'time' = 'other' then coalesce(nullif(left(btrim(payload ->> 'timeText'), 40), ''), '미정') else v_time end,
    planbit.label('{"seoul":"서울·수도권","busan":"부산","gimhae":"김해·경남","etc":"그 외 지역","tbd":"미정"}', payload ->> 'region'),
    nullif(left(btrim(payload ->> 'hall'), 60), ''),
    planbit.label('{"a":"50명 이하","b":"51~100명","c":"101~200명","d":"201명 이상","tbd":"미정"}', payload ->> 'total'),
    planbit.label('{"a":"10명 이하","b":"11~20명","c":"21~40명","d":"41명 이상","tbd":"미정"}', payload ->> 'japan'),
    v_needs,
    case when payload -> 'needs' ? 'family'
      then planbit.labels('{"before":"예식 전 대기실·인사","after":"예식 후 사진·식사 자리","eve":"전날 양가 식사","meeting":"상견례"}', payload -> 'scenes')
      else '{}' end,
    nullif(left(btrim(payload ->> 'note'), 300), ''),
    planbit.label('{"hall":"예식장","hotel":"호텔","outdoor":"야외·하우스","trad":"전통혼례","tbd":"미정"}', payload ->> 'style'),
    planbit.label('{"none":"거의 못 함","some":"조금 가능","most":"대부분 가능"}', payload ->> 'jpKorean'),
    case when payload -> 'needs' ? 'mc'
      then planbit.label('{"ko":"한국어 중심, 일본어는 요약","half":"한국어·일본어 반반","ja":"일본어 중심, 한국어는 요약","tbd":"미정"}', payload ->> 'mcLang') end,
    planbit.label('{"d1":"예식 전날","d3":"2~3일 전","d4":"4일 이상 전","tbd":"미정"}', payload ->> 'arrival'),
    planbit.label('{"groom":"신랑","bride":"신부","family":"가족","planner":"웨딩플래너"}', payload ->> 'role'),
    planbit.label('{"kr":"한국 측","jp":"일본 측"}', payload ->> 'side'),
    planbit.label('{"chat":"채팅","call":"통화","video":"화상 통화"}', payload ->> 'consult'),
    planbit.label('{"blog":"블로그","search":"검색","friend":"지인 소개","etc":"기타"}', payload ->> 'found')
  );
  return v_receipt;
end $$;

revoke all on function planbit.label(jsonb, text), planbit.labels(jsonb, jsonb) from public, anon, authenticated;
revoke all on function public.submit_planbit_inquiry(jsonb) from public, anon, authenticated;
grant execute on function public.submit_planbit_inquiry(jsonb) to anon;

-- ===== 아래는 Supabase 확장(pg_cron, pg_net)이 필요한 부분 =====

-- 안내한 보관 기간(1년)이 지나기 전에 문의를 지운다. 매일 새벽 4시(한국 시간)에 실행.
create extension if not exists pg_cron;
select cron.schedule(
  'planbit-inquiries-retention',
  '0 19 * * *',
  $$delete from planbit.inquiries where created_at < now() - interval '1 year' + interval '2 days'$$
);

-- 새 문의를 구글 시트(Apps Script 웹 앱)로 보낸다. 시트가 한 줄을 더하고 메일로 알린다.
-- 주소와 비밀값은 저장소에 적지 않고 planbit.settings 에 넣는다 (sheet_url, sheet_secret). 주소가 없으면 보내지 않는다.
-- 시트의 열은 여기서 보내는 순서와 이름을 그대로 따른다.
create extension if not exists pg_net;

create table planbit.settings (key text primary key, value text not null);
alter table planbit.settings enable row level security;
revoke all on planbit.settings from public, anon, authenticated;

create function planbit.notify_inquiry() returns trigger
language plpgsql security definer set search_path = '' as $$
declare
  v_url text; v_secret text;
begin
  select value into v_url from planbit.settings where key = 'sheet_url';
  select value into v_secret from planbit.settings where key = 'sheet_secret';
  if v_url is null or v_url = '' then return new; end if;
  perform net.http_post(
    url := v_url,
    headers := '{"Content-Type": "application/json"}'::jsonb,
    timeout_milliseconds := 20000,
    body := jsonb_build_object('secret', v_secret, 'receipt', new.receipt, 'cells', jsonb_build_array(
      jsonb_build_array('문의 번호', new.receipt),
      jsonb_build_array('받은 시각', to_char(new.created_at at time zone 'Asia/Seoul', 'YYYY-MM-DD HH24:MI')),
      jsonb_build_array('언어', case new.lang when 'ja' then '일본어' else '한국어' end),
      jsonb_build_array('문의하시는 분', nullif(concat_ws(' / ', new.asker_role, new.asker_side), '')),
      jsonb_build_array('예식일', coalesce(to_char(new.wedding_date, 'YYYY-MM-DD'), '미정 (' || new.wedding_when || ')')),
      jsonb_build_array('시작 시간', new.start_time),
      jsonb_build_array('지역', new.region),
      jsonb_build_array('예식 형태', new.venue_type),
      jsonb_build_array('예식장', new.hall),
      jsonb_build_array('전체 하객', new.guests_total),
      jsonb_build_array('일본 측 하객', new.guests_japan),
      jsonb_build_array('일본 측 한국어', new.family_korean),
      jsonb_build_array('필요한 도움', array_to_string(new.needs, ', ')),
      jsonb_build_array('사회 언어', new.mc_language),
      jsonb_build_array('통역 상황', array_to_string(new.scenes, ', ')),
      jsonb_build_array('일본 가족 입국', new.arrival),
      jsonb_build_array('상담 방식', new.consult_by),
      jsonb_build_array('알게 된 경로', new.found_via),
      jsonb_build_array('기타', new.note))));
  return new;
exception when others then
  return new; -- 알림이 실패해도 문의 저장은 막지 않는다
end $$;
revoke all on function planbit.notify_inquiry() from public, anon, authenticated;

create trigger inquiries_notify after insert on planbit.inquiries
  for each row execute function planbit.notify_inquiry();
