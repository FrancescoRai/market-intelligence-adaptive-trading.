# Review-to-Order-Intent Bridge

A strict bridge between selected opportunity assessment, trade-candidate decision and the existing read-only reconciliation bridge. It produces only a DRAFT order-intent record when all identity, cutoff, classification, scenario and review-bridge checks pass. No automatic sizing: quantity and order parameters are explicit inputs. Otherwise it returns blockers and no draft. No broker, paper fill, submission or live execution is implemented. Tests written; not executed.
