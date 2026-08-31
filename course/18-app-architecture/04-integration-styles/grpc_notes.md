# The triage contract as gRPC

```proto
syntax = "proto3";
package support.triage.v1;

service Triage {
  // Unary: one ticket in, one result out.
  rpc TriageTicket(TriageRequest) returns (TriageResult);
  // Server streaming: summary tokens as they are generated.
  rpc StreamSummary(TriageRequest) returns (stream SummaryChunk);
}

message TriageRequest {
  string subject = 1;
  string body = 2;
}

enum Category { CATEGORY_UNSPECIFIED = 0; BILLING = 1; BUG = 2; ACCOUNT = 3; HOW_TO = 4; OTHER = 5; }
enum Priority { PRIORITY_UNSPECIFIED = 0; LOW = 1; NORMAL = 2; HIGH = 3; URGENT = 4; }

message TriageResult {
  Category category = 1;
  Priority priority = 2;
  string summary = 3;
}

message SummaryChunk { string text = 1; }
```

Notes compared with the OpenAPI contract:

- Field numbers, not names, are the wire contract: never reuse a number; add fields with new numbers.
- Enums need an `UNSPECIFIED = 0` value because proto3 defaults to zero.
- Versioning lives in the package name (`v1`), so `v2` can run side by side.
- Code generation (`grpcio-tools`) produces typed stubs in Python and other languages.
- Deadlines are set per call by the client and propagated: the equivalent of the timeouts from module 17.
