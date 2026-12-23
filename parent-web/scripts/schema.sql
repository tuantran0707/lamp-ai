CREATE TABLE IF NOT EXISTS lumi_device (
  id integer PRIMARY KEY CHECK (id = 1),
  snapshot jsonb,
  last_seen timestamptz
);
INSERT INTO lumi_device(id) VALUES (1) ON CONFLICT DO NOTHING;
ALTER TABLE lumi_device ADD COLUMN IF NOT EXISTS camera_networks jsonb;

CREATE TABLE IF NOT EXISTS lumi_command (
  id uuid PRIMARY KEY,
  body jsonb NOT NULL,
  status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','sent','done','failed','expired','unknown')),
  created_at timestamptz NOT NULL DEFAULT now(),
  delivered_at timestamptz,
  message text
);
CREATE INDEX IF NOT EXISTS lumi_commands_queue ON lumi_command(status, created_at);

CREATE TABLE IF NOT EXISTS lumi_media_upload (
  id uuid PRIMARY KEY REFERENCES lumi_command(id) ON DELETE CASCADE,
  data bytea NOT NULL CHECK (octet_length(data) BETWEEN 1 AND 3145728)
);

CREATE TABLE IF NOT EXISTS lumi_login_window (
  id integer PRIMARY KEY CHECK (id = 1),
  started_at timestamptz NOT NULL DEFAULT now(),
  attempts integer NOT NULL
);
