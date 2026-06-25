/* Copyright (c) 2026, Oracle and/or its affiliates */
define([], function () {
  'use strict';

  var PageModule = function PageModule() {};

  // Count distinct non-empty values of a field (KPI band: Distinct Items / Distinct Projects).
  PageModule.prototype.distinctCount = function (arr, field) {
    if (!arr || !arr.length) return 0;
    var seen = Object.create(null);
    var n = 0;
    for (var i = 0; i < arr.length; i++) {
      var v = arr[i] ? arr[i][field] : null;
      if (v != null && v !== '' && !seen[v]) { seen[v] = 1; n++; }
    }
    return n;
  };

  return PageModule;
});
