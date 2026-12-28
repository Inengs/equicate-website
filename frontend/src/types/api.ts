export type Parent = {
  id: string;
  email: string;
  email_verified_at: string | null;
  created_at: string;
};

export type Learner = {
  id: string;
  display_name: string;
  class_level: "P4" | "P5" | "P6";
  curriculum_version_id: string;
  status: "pending_consent" | "active" | "deactivated";
  created_at: string;
};

export type Consent = {
  id: string;
  notice_version: string;
  consent_scope: string;
  granted_at: string;
  withdrawn_at: string | null;
};

export class ApiError extends Error {
  constructor(
    message: string,
    readonly code: string,
    readonly status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}
