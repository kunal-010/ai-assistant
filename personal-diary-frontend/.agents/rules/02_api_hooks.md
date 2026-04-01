---
trigger: always_on
---

# API Hooks and React Query Standards

Follow these standards for all API-related hooks and React Query usage.

## 1. Hook Location and Organization
* **Shared Directory**: Allhooks that interact with the backend API must be located in `src/shared/hooks/api/`.
* **No Page-Level API Hooks**: Do not create API-specific hooks within page directories (e.g., `src/pages/feature/hooks/`).
* **Resource Consolidation**: Group related API operations (queries and mutations) for the same resource into a single hook file named after that resource (e.g., `journal-entry.ts`).

## 2. React Query Keys
* **Centralized Constants**: All React Query keys must be defined as constants in `src/shared/constants/query-keys.ts`.
* **Naming Convention**: Constant names must be uppercase and suffixed with `_QUERY_KEY` (e.g., `JOURNAL_ENTRIES_QUERY_KEY = "journal-entries"`).
* **No Inline Strings**: Never use hardcoded strings for `queryKey` within hook files. Always import the corresponding constant.

## 3. Hook Structure
* **Export Types**: Export necessary types (options, response types, etc.) from the hook file if they are used by components.
* **Derived State**: Keep data transformation logic (like formatting dates for the UI) within the hook to keep components clean.
