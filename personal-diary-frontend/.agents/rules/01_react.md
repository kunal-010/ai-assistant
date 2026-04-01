---
trigger: always_on
---

While implementing this feature follow all codebase's conventions & standards. Code  like a lead frontend engineer.
* Image all possible UI Components. Each should have single responsibility. Segregate UI & data model layer. Now try to wire all the components.
* First plan out all the components. Then plan out the structure of your state. Always two states : One original one (never updated) & second one is derived from original which can be updated on user actions.
* Avoid Unneeded state fields. Always normalize the state & remove the unneeded state fields.
* All functions in component needs to be pure functions.
* Always try to use useEffect with dependencies to avoid code duplication instead of using functions.
* Single responsibility principle
* 1 component per file
* follow codebase's file & folder structure conventions.