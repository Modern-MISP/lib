"""TypedDicts describing ``DictMixin.asdict()`` results.

GENERATED FILE - DO NOT EDIT.
Regenerate with: ``uv run python scripts/generate_model_dicts.py``
"""

from datetime import date, datetime
from typing import TypedDict

class AttributeDict(TypedDict, total=False):
    id: int
    uuid: str
    event_id: int
    object_id: int
    object_relation: str | None
    category: str
    type: str
    value1: str
    value2: str
    to_ids: bool
    timestamp: datetime
    distribution: int
    sharing_group_id: int
    comment: str | None
    deleted: bool
    disable_correlation: bool
    first_seen: int | None
    last_seen: int | None
    value: str

class EventDict(TypedDict, total=False):
    id: int
    uuid: str
    org_id: int
    date: date
    info: str
    user_id: int
    published: bool
    analysis: int
    attribute_count: int | None
    orgc_id: int
    timestamp: datetime
    distribution: int
    sharing_group_id: int
    proposal_email_lock: bool
    first_publication: int
    locked: bool
    threat_level_id: int
    publish_timestamp: datetime
    sighting_timestamp: int
    disable_correlation: bool
    extends_uuid: str | None
    protected: bool | None

class EventTagDict(TypedDict, total=False):
    id: int
    event_id: int
    tag_id: int
    local: bool
    relationship_type: str | None

class FeedDict(TypedDict, total=False):
    id: int
    name: str
    provider: str
    url: str
    rules: str | None
    enabled: bool | None
    distribution: int
    sharing_group_id: int
    tag_id: int
    default: bool | None
    source_format: str | None
    fixed_event: bool
    delta_merge: bool
    event_id: int
    publish: bool
    override_ids: bool
    settings: str | None
    input_source: str
    delete_local_file: bool | None
    lookup_visible: bool | None
    headers: str | None
    caching_enabled: bool
    force_to_ids: bool
    orgc_id: int
    tag_collection_id: int
    lock_events: bool

class GalaxyDict(TypedDict, total=False):
    id: int
    uuid: str
    name: str
    type: str
    description: str
    version: str
    icon: str
    namespace: str
    kill_chain_order: str | None
    enabled: bool
    local_only: bool
    default: bool
    org_id: int
    orgc_id: int
    created: datetime
    modified: datetime
    distribution: int

class GalaxyClusterDict(TypedDict, total=False):
    id: int
    uuid: str
    collection_uuid: str
    type: str
    value: str
    tag_name: str
    description: str | None
    galaxy_id: int
    source: str
    authors: list[str]
    version: int | None
    distribution: int
    sharing_group_id: int | None
    org_id: int
    orgc_id: int
    default: bool
    locked: bool
    extends_uuid: str | None
    extends_version: int | None
    published: bool
    deleted: bool

class GalaxyClusterRelationDict(TypedDict, total=False):
    id: int
    galaxy_cluster_id: int
    referenced_galaxy_cluster_id: int
    referenced_galaxy_cluster_uuid: str
    referenced_galaxy_cluster_type: str
    galaxy_cluster_uuid: str
    distribution: int
    sharing_group_id: int | None
    default: bool

class GalaxyElementDict(TypedDict, total=False):
    id: int
    galaxy_cluster_id: int
    key: str
    value: str

class GalaxyReferenceDict(TypedDict, total=False):
    id: int
    galaxy_cluster_id: int
    referenced_galaxy_cluster_id: int
    referenced_galaxy_cluster_uuid: str
    referenced_galaxy_cluster_type: str
    referenced_galaxy_cluster_value: str

class ObjectDict(TypedDict, total=False):
    id: int
    uuid: str | None
    name: str | None
    meta_category: str | None
    description: str | None
    template_uuid: str | None
    template_version: int
    event_id: int
    timestamp: datetime
    distribution: int
    sharing_group_id: int | None
    comment: str
    deleted: bool
    first_seen: int | None
    last_seen: int | None

class ObjectTemplateDict(TypedDict, total=False):
    id: int
    user_id: int
    org_id: int
    uuid: str | None
    name: str | None
    meta_category: str | None
    description: str | None
    version: int
    requirements: dict | None
    fixed: bool
    active: bool

class ObjectTemplateElementDict(TypedDict, total=False):
    id: int
    object_template_id: int
    object_relation: str | None
    type: str | None
    ui_priority: int
    categories: list[str] | None
    sane_default: list[str] | None
    values_list: list[str] | None
    description: str | None
    disable_correlation: bool | None
    multiple: bool

class OrganisationDict(TypedDict, total=False):
    id: int
    name: str
    date_created: datetime
    date_modified: datetime
    description: str | None
    type: str
    nationality: str
    sector: str
    created_by: int
    uuid: str | None
    contacts: str | None
    local: bool
    restricted_to_domain: list[str] | None
    landingpage: str | None
    user_count: int | None

class RoleDict(TypedDict, total=False):
    id: int
    name: str
    created: datetime | None
    modified: datetime | None
    default_role: bool
    memory_limit: str | None
    max_execution_time: str | None
    restricted_to_site_admin: bool
    restsearch_limit_result: int | None
    enforce_rate_limit: bool
    rate_limit_count: bool
    perm_add: bool | None
    perm_modify: bool | None
    perm_modify_org: bool | None
    perm_publish: bool | None
    perm_delegate: bool
    perm_sync: bool | None
    perm_sync_authoritative: bool
    perm_sync_internal: bool
    perm_admin: bool | None
    perm_analyst_data: bool
    perm_audit: bool | None
    perm_auth: bool
    perm_site_admin: bool
    perm_regexp_access: bool
    perm_tagger: bool
    perm_template: bool
    perm_sharing_group: bool
    perm_tag_editor: bool
    perm_sighting: bool
    perm_object_template: bool
    perm_publish_zmq: bool
    perm_publish_kafka: bool
    perm_decaying: bool
    perm_galaxy_editor: bool
    perm_warninglist: bool
    perm_view_feed_correlations: bool
    perm_full: bool | None
    perm_skip_otp: bool
    perm_server_sign: bool
    permission: str
    permission_description: str

class ServerDict(TypedDict, total=False):
    id: int
    name: str
    url: str
    authkey: str
    org_id: int
    push: bool
    pull: bool
    push_sightings: bool
    push_galaxy_clusters: bool
    pull_galaxy_clusters: bool
    push_analyst_data: bool
    pull_analyst_data: bool
    last_pulled_id: int | None
    last_pushed_id: int | None
    organization: str | None
    remote_org_id: int
    publish_without_email: bool
    unpublish_event: bool
    self_signed: bool
    pull_rules: str
    push_rules: str
    cert_file: str | None
    client_cert_file: str | None
    internal: bool
    skip_proxy: bool
    caching_enabled: bool
    priority: int
    remove_missing_tags: bool
    push_collections: bool
    pull_collections: bool

class SharingGroupDict(TypedDict, total=False):
    id: int
    name: str
    releasability: str
    description: str
    uuid: str
    organisation_uuid: str
    org_id: int
    sync_user_id: int
    active: bool
    created: datetime
    modified: datetime
    local: bool
    roaming: bool

class SharingGroupOrgDict(TypedDict, total=False):
    id: int
    sharing_group_id: int
    org_id: int
    extend: bool

class SharingGroupServerDict(TypedDict, total=False):
    id: int
    sharing_group_id: int
    server_id: int
    all_orgs: bool

class TagDict(TypedDict, total=False):
    id: int
    name: str
    colour: str
    exportable: bool
    org_id: int
    user_id: int
    hide_tag: bool
    numerical_value: int | None
    is_galaxy: bool
    is_custom_galaxy: bool
    local_only: bool

class UserDict(TypedDict, total=False):
    id: int
    password: str
    org_id: int
    server_id: int
    email: str
    autoalert: bool
    authkey: str | None
    invited_by: int
    gpgkey: str | None
    certif_public: str | None
    nids_sid: int
    termsaccepted: bool
    newsread: int | None
    role_id: int
    change_pw: int
    contactalert: bool
    disabled: bool
    expiration: datetime | None
    current_login: int | None
    last_login: int | None
    force_logout: bool
    date_created: int | None
    date_modified: int | None
    sub: str | None
    external_auth_required: bool
    external_auth_key: str | None
    last_api_access: int | None
    notification_daily: bool
    notification_weekly: bool
    notification_monthly: bool
    totp: str | None
    hotp_counter: int | None
    last_pw_change: int | None
