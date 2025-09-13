--
-- PostgreSQL database dump
--

-- Dumped from database version 16.9 (Ubuntu 16.9-0ubuntu0.24.04.1)
-- Dumped by pg_dump version 16.9 (Ubuntu 16.9-0ubuntu0.24.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: plans; Type: TABLE; Schema: public; Owner: vpnbot_user
--

CREATE TABLE public.plans (
    id integer NOT NULL,
    name character varying NOT NULL,
    data_limit_mb integer NOT NULL,
    duration_days integer NOT NULL,
    price integer NOT NULL,
    created_at timestamp with time zone DEFAULT now()
);


ALTER TABLE public.plans OWNER TO vpnbot_user;

--
-- Name: plans_id_seq; Type: SEQUENCE; Schema: public; Owner: vpnbot_user
--

CREATE SEQUENCE public.plans_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.plans_id_seq OWNER TO vpnbot_user;

--
-- Name: plans_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: vpnbot_user
--

ALTER SEQUENCE public.plans_id_seq OWNED BY public.plans.id;


--
-- Name: user_vpns; Type: TABLE; Schema: public; Owner: vpnbot_user
--

CREATE TABLE public.user_vpns (
    id integer NOT NULL,
    user_id bigint NOT NULL,
    plan_id integer NOT NULL,
    username character varying NOT NULL,
    password character varying NOT NULL,
    data_used_mb integer,
    active integer,
    created_at timestamp with time zone DEFAULT now(),
    expiration_date timestamp with time zone
);


ALTER TABLE public.user_vpns OWNER TO vpnbot_user;

--
-- Name: user_vpns_id_seq; Type: SEQUENCE; Schema: public; Owner: vpnbot_user
--

CREATE SEQUENCE public.user_vpns_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.user_vpns_id_seq OWNER TO vpnbot_user;

--
-- Name: user_vpns_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: vpnbot_user
--

ALTER SEQUENCE public.user_vpns_id_seq OWNED BY public.user_vpns.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: vpnbot_user
--

CREATE TABLE public.users (
    id integer NOT NULL,
    telegram_id bigint NOT NULL,
    first_name character varying,
    last_name character varying,
    username character varying,
    wallet_balance integer,
    created_at timestamp with time zone DEFAULT now(),
    name character varying(255) DEFAULT ''::character varying
);


ALTER TABLE public.users OWNER TO vpnbot_user;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: vpnbot_user
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_id_seq OWNER TO vpnbot_user;

--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: vpnbot_user
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: plans id; Type: DEFAULT; Schema: public; Owner: vpnbot_user
--

ALTER TABLE ONLY public.plans ALTER COLUMN id SET DEFAULT nextval('public.plans_id_seq'::regclass);


--
-- Name: user_vpns id; Type: DEFAULT; Schema: public; Owner: vpnbot_user
--

ALTER TABLE ONLY public.user_vpns ALTER COLUMN id SET DEFAULT nextval('public.user_vpns_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: vpnbot_user
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: plans; Type: TABLE DATA; Schema: public; Owner: vpnbot_user
--

COPY public.plans (id, name, data_limit_mb, duration_days, price, created_at) FROM stdin;
1	test	100	1	0	2025-08-16 16:22:14.591829+00
2	30 day 30 G	30720	30	85	2025-08-16 16:22:14.591829+00
3	30 day 50 G	51200	30	150	2025-08-16 16:22:14.591829+00
4	30 day 100 G	102400	30	250	2025-08-16 16:22:14.591829+00
\.


--
-- Data for Name: user_vpns; Type: TABLE DATA; Schema: public; Owner: vpnbot_user
--

COPY public.user_vpns (id, user_id, plan_id, username, password, data_used_mb, active, created_at, expiration_date) FROM stdin;
1	6100084604	1	amir-2539	randompass123	0	1	2025-08-18 18:30:44.365167+00	2025-08-19 18:30:44.365167+00
2	6100084604	1	amir-2519	randompass123	0	1	2025-08-19 06:38:12.537652+00	2025-08-20 06:38:12.537652+00
3	6100084604	4	amir-7910	randompass123	0	1	2025-08-19 07:16:22.983801+00	2025-09-18 07:16:22.983801+00
5	1385889793	1	kazee-2024	197982	0	1	2025-08-19 15:45:09.722311+00	2025-08-20 15:45:09.722311+00
4	1385889793	1	kazee-6690	940180	0	1	2025-08-19 07:37:34.286861+00	2025-08-20 15:45:25.586296+00
6	1385889793	1	kazee-2501	399764	0	1	2025-08-19 15:56:36.97251+00	2025-08-20 15:56:36.97251+00
7	1078003547	1	emadd-8146	189432	0	1	2025-08-19 15:58:37.873648+00	2025-08-20 15:58:37.873648+00
8	788991466	1	kirbozorg-6757	579742	0	1	2025-08-19 16:44:51.236829+00	2025-08-20 16:44:51.236829+00
9	1385889793	1	kazee-4141	637530	0	1	2025-08-19 16:52:56.309041+00	2025-08-20 16:52:56.309041+00
10	1385889793	1	kazee-6194	911809	0	1	2025-08-19 16:53:03.44813+00	2025-08-20 16:53:03.44813+00
11	1385889793	1	kazee-4121	601523	0	1	2025-08-19 16:55:17.160977+00	2025-08-20 16:55:17.160977+00
12	105200103	1	kir123-5143	782285	0	1	2025-08-19 17:09:54.453123+00	2025-08-20 17:09:54.453123+00
13	1385889793	1	kazee-6594	230426	0	1	2025-08-19 17:14:04.718244+00	2025-08-20 17:14:04.718244+00
14	1385889793	1	kazee-9913	792487	0	1	2025-08-19 17:14:11.966775+00	2025-08-20 17:14:11.966775+00
15	898336283	1	amir123-3795	676562	0	1	2025-08-19 17:41:06.917024+00	2025-08-20 17:41:06.917024+00
16	214735095	1	engineerfereshteh-1796	907006	0	1	2025-08-19 18:22:01.901242+00	2025-08-20 18:22:01.901242+00
17	1385889793	2	kazee-9268	769540	0	1	2025-08-20 09:48:14.778275+00	2025-09-19 09:48:14.778275+00
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: vpnbot_user
--

COPY public.users (id, telegram_id, first_name, last_name, username, wallet_balance, created_at, name) FROM stdin;
8	7306585472	Dr.VPN	\N	\N	0	2025-08-19 07:00:42.038484+00	\N
2	6100084604	.	\N	Amir	9850	2025-08-18 18:22:05.643353+00	Amir
9	1078003547	EddyOne	\N	emadd	100	2025-08-19 15:58:15.078853+00	عماد
10	788991466	AmirAli	\N	Kirbozorg	0	2025-08-19 16:44:08.591151+00	امیر
11	105200103	Aroozi	\N	Kir123	100	2025-08-19 17:07:37.5375+00	کیر
12	898336283	Sajad	Kanani	amir123	0	2025-08-19 17:40:46.805552+00	امیر
13	214735095	Fereshteh	\N	EngineerFereshteh	250	2025-08-19 18:20:59.349326+00	فرشته
1	1385889793	AmirHossein	\N	kazee	15	2025-08-18 18:21:48.071686+00	امیرحسین
\.


--
-- Name: plans_id_seq; Type: SEQUENCE SET; Schema: public; Owner: vpnbot_user
--

SELECT pg_catalog.setval('public.plans_id_seq', 4, true);


--
-- Name: user_vpns_id_seq; Type: SEQUENCE SET; Schema: public; Owner: vpnbot_user
--

SELECT pg_catalog.setval('public.user_vpns_id_seq', 17, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: vpnbot_user
--

SELECT pg_catalog.setval('public.users_id_seq', 13, true);


--
-- Name: plans plans_name_key; Type: CONSTRAINT; Schema: public; Owner: vpnbot_user
--

ALTER TABLE ONLY public.plans
    ADD CONSTRAINT plans_name_key UNIQUE (name);


--
-- Name: plans plans_pkey; Type: CONSTRAINT; Schema: public; Owner: vpnbot_user
--

ALTER TABLE ONLY public.plans
    ADD CONSTRAINT plans_pkey PRIMARY KEY (id);


--
-- Name: user_vpns user_vpns_pkey; Type: CONSTRAINT; Schema: public; Owner: vpnbot_user
--

ALTER TABLE ONLY public.user_vpns
    ADD CONSTRAINT user_vpns_pkey PRIMARY KEY (id);


--
-- Name: user_vpns user_vpns_username_key; Type: CONSTRAINT; Schema: public; Owner: vpnbot_user
--

ALTER TABLE ONLY public.user_vpns
    ADD CONSTRAINT user_vpns_username_key UNIQUE (username);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: vpnbot_user
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: ix_plans_id; Type: INDEX; Schema: public; Owner: vpnbot_user
--

CREATE INDEX ix_plans_id ON public.plans USING btree (id);


--
-- Name: ix_user_vpns_id; Type: INDEX; Schema: public; Owner: vpnbot_user
--

CREATE INDEX ix_user_vpns_id ON public.user_vpns USING btree (id);


--
-- Name: ix_users_id; Type: INDEX; Schema: public; Owner: vpnbot_user
--

CREATE INDEX ix_users_id ON public.users USING btree (id);


--
-- Name: ix_users_telegram_id; Type: INDEX; Schema: public; Owner: vpnbot_user
--

CREATE UNIQUE INDEX ix_users_telegram_id ON public.users USING btree (telegram_id);


--
-- Name: user_vpns user_vpns_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: vpnbot_user
--

ALTER TABLE ONLY public.user_vpns
    ADD CONSTRAINT user_vpns_plan_id_fkey FOREIGN KEY (plan_id) REFERENCES public.plans(id);


--
-- Name: user_vpns user_vpns_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: vpnbot_user
--

ALTER TABLE ONLY public.user_vpns
    ADD CONSTRAINT user_vpns_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(telegram_id);


--
-- PostgreSQL database dump complete
--

