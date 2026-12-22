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
  guests_total  text,
  guests_japan  text,
  needs         text[] not null,
  scenes        text[] not null default '{}',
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
                                 guests_total, guests_japan, needs, scenes, note)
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
    nullif(left(btrim(payload ->> 'note'), 300), '')
  );
  return v_receipt;
end $$;

revoke all on function planbit.label(jsonb, text), planbit.labels(jsonb, jsonb) from public, anon, authenticated;
revoke all on function public.submit_planbit_inquiry(jsonb) from public, anon, authenticated;
grant execute on function public.submit_planbit_inquiry(jsonb) to anon;

-- 안내한 보관 기간(1년)이 지나기 전에 문의를 지운다. 매일 새벽 4시(한국 시간)에 실행.
create extension if not exists pg_cron;
select cron.schedule(
  'planbit-inquiries-retention',
  '0 19 * * *',
  $$delete from planbit.inquiries where created_at < now() - interval '1 year' + interval '2 days'$$
);
