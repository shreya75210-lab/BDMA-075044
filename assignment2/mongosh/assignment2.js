// Assignment 2 — Formula 1 analytics (2015–2026)
// Student: Shreya Khandelwal | Roll no.: 075044
// Database: F1_analytics_2015-2026
// The Compass-ready JSON wrappers in assignment2/queries/ implement these same
// three aggregation pipelines. Import only each wrapper's "pipeline" array.

const f1 = db.getSiblingDB("F1_analytics_2015-2026");
const raceResults = f1.getCollection("race_results");

print("\n====================================================");
print("ASSIGNMENT 2 — F1 CONSTRUCTOR PERFORMANCE ANALYSIS");
print("====================================================");

print("\n=== SOURCE COLLECTION COUNTS ===");
printjson({
  circuits: f1.circuits.countDocuments({}),
  constructors: f1.constructors.countDocuments({}),
  drivers: f1.drivers.countDocuments({}),
  constructor_standings: f1.constructor_standings.countDocuments({}),
  driver_standings: f1.driver_standings.countDocuments({}),
  pit_stops: f1.pit_stops.countDocuments({}),
  qualifying_results: f1.qualifying_results.countDocuments({}),
  race_results: f1.race_results.countDocuments({}),
  races: f1.races.countDocuments({})
});

function showResults(title, pipeline) {
  print("\n=== " + title + " ===");
  const rows = raceResults.aggregate(pipeline, {allowDiskUse: true}).toArray();
  printjson(rows);
  print("Documents returned: " + rows.length);
  return rows;
}

// BP1 Q1 — Status flags are created before grouping, and constructor details
// are attached through a correlated lookup pipeline.
const overallReliability = [
  {$set: {
    startedFlag: {$cond: [{$in: ["$positionText", ["DNS", "DNP"]]}, 0, 1]},
    dnfFlag: {$cond: [{$eq: ["$positionText", "DNF"]}, 1, 0]},
    dsqFlag: {$cond: [{$eq: ["$positionText", "DSQ"]}, 1, 0]},
    ncFlag: {$cond: [{$eq: ["$positionText", "NC"]}, 1, 0]},
    classifiedFlag: {$cond: [{$isNumber: "$positionNumber"}, 1, 0]}
  }},
  {$group: {
    _id: "$constructorId",
    raceEntries: {$sum: 1},
    actualStarts: {$sum: "$startedFlag"},
    dnfs: {$sum: "$dnfFlag"},
    disqualifications: {$sum: "$dsqFlag"},
    notClassified: {$sum: "$ncFlag"},
    classifiedFinishes: {$sum: "$classifiedFlag"}
  }},
  {$match: {actualStarts: {$gte: 100}}},
  {$lookup: {
    from: "constructors",
    let: {key: "$_id"},
    pipeline: [
      {$match: {$expr: {$eq: ["$id", "$$key"]}}},
      {$project: {_id: 0, id: 1, name: 1, nationality: 1}}
    ],
    as: "constructorInfo"
  }},
  {$unwind: "$constructorInfo"},
  {$set: {
    dnfRatePct: {$round: [{$multiply: [{$divide: ["$dnfs", "$actualStarts"]}, 100]}, 2]},
    classifiedFinishRatePct: {$round: [{$multiply: [{$divide: ["$classifiedFinishes", "$actualStarts"]}, 100]}, 2]}
  }},
  {$project: {
    _id: 0,
    constructorId: "$_id",
    constructorName: "$constructorInfo.name",
    nationality: "$constructorInfo.nationality",
    raceEntries: 1,
    actualStarts: 1,
    dnfs: 1,
    disqualifications: 1,
    notClassified: 1,
    classifiedFinishes: 1,
    dnfRatePct: 1,
    classifiedFinishRatePct: 1
  }},
  {$sort: {dnfRatePct: -1, actualStarts: -1, constructorName: 1}}
];
showResults("BP1 Q1 — Overall Constructor Reliability (minimum 100 starts)", overallReliability);

// BP1 Q2 — Project compact numeric status flags, aggregate per constructor
// and season, then rank eligible constructors within each season.
const seasonalReliability = [
  {$match: {
    year: {$gte: 2015, $lte: 2026},
    constructorId: {$type: "string"},
    positionText: {$type: "string"}
  }},
  {$project: {
    year: 1,
    constructorId: 1,
    positionText: 1,
    startedFlag: {$cond: [{$in: ["$positionText", ["DNS", "DNP"]]}, 0, 1]},
    dnfFlag: {$cond: [{$eq: ["$positionText", "DNF"]}, 1, 0]},
    dsqFlag: {$cond: [{$eq: ["$positionText", "DSQ"]}, 1, 0]},
    ncFlag: {$cond: [{$eq: ["$positionText", "NC"]}, 1, 0]}
  }},
  {$group: {
    _id: {season: "$year", constructor: "$constructorId"},
    entries: {$count: {}},
    starts: {$sum: "$startedFlag"},
    dnfs: {$sum: "$dnfFlag"},
    dsqs: {$sum: "$dsqFlag"},
    notClassified: {$sum: "$ncFlag"}
  }},
  {$match: {starts: {$gte: 20}}},
  {$set: {
    dnfRatePct: {$round: [{$multiply: [{$divide: ["$dnfs", "$starts"]}, 100]}, 2]}
  }},
  {$setWindowFields: {
    partitionBy: "$_id.season",
    sortBy: {dnfRatePct: -1, starts: -1, "_id.constructor": 1},
    output: {seasonReliabilityRank: {$rank: {}}}
  }},
  {$lookup: {
    from: "constructors",
    let: {key: "$_id.constructor"},
    pipeline: [
      {$match: {$expr: {$eq: ["$id", "$$key"]}}},
      {$project: {_id: 0, name: 1, nationality: 1}}
    ],
    as: "constructorInfo"
  }},
  {$unwind: "$constructorInfo"},
  {$project: {
    _id: 0,
    season: "$_id.season",
    constructorId: "$_id.constructor",
    constructorName: "$constructorInfo.name",
    nationality: "$constructorInfo.nationality",
    seasonReliabilityRank: 1,
    entries: 1,
    starts: 1,
    dnfs: 1,
    dsqs: 1,
    notClassified: 1,
    dnfRatePct: 1
  }},
  {$sort: {season: 1, seasonReliabilityRank: 1, constructorName: 1}}
];
showResults("BP1 Q2 — Seasonal Constructor Reliability (minimum 20 starts)", seasonalReliability);

// BP2 Q1 — First aggregate driver-season records, then use $top to obtain the
// leading and lowest-scoring participating drivers in each constructor-season.
const leadingDriverConcentration = [
  {$project: {
    year: 1,
    constructorId: 1,
    driverId: 1,
    pointsForSeason: {$ifNull: ["$points", 0]},
    startedFlag: {$cond: [{$in: ["$positionText", ["DNS", "DNP"]]}, 0, 1]}
  }},
  {$group: {
    _id: {season: "$year", constructor: "$constructorId", driver: "$driverId"},
    driverPoints: {$sum: "$pointsForSeason"},
    driverStarts: {$sum: "$startedFlag"}
  }},
  {$match: {driverStarts: {$gt: 0}}},
  {$project: {
    season: "$_id.season",
    constructorId: "$_id.constructor",
    driverId: "$_id.driver",
    driverPoints: 1,
    driverStarts: 1
  }},
  {$group: {
    _id: {season: "$season", constructor: "$constructorId"},
    teamPoints: {$sum: "$driverPoints"},
    teamStarts: {$sum: "$driverStarts"},
    participatingDrivers: {$sum: 1},
    leadingDriver: {$top: {
      sortBy: {driverPoints: -1, driverId: 1},
      output: {driverId: "$driverId", points: "$driverPoints", starts: "$driverStarts"}
    }},
    lowestScoringDriver: {$top: {
      sortBy: {driverPoints: 1, driverId: 1},
      output: {driverId: "$driverId", points: "$driverPoints", starts: "$driverStarts"}
    }},
    driverContributions: {$push: {
      driverId: "$driverId",
      points: "$driverPoints",
      starts: "$driverStarts"
    }}
  }},
  {$match: {teamStarts: {$gte: 30}, participatingDrivers: {$gte: 2}}},
  {$lookup: {
    from: "constructors",
    localField: "_id.constructor",
    foreignField: "id",
    as: "constructorInfo"
  }},
  {$unwind: "$constructorInfo"},
  {$lookup: {
    from: "drivers",
    localField: "leadingDriver.driverId",
    foreignField: "id",
    as: "leadingDriverInfo"
  }},
  {$unwind: "$leadingDriverInfo"},
  {$set: {
    leadingDriverSharePct: {$cond: [
      {$gt: ["$teamPoints", 0]},
      {$round: [{$multiply: [{$divide: ["$leadingDriver.points", "$teamPoints"]}, 100]}, 2]},
      null
    ]},
    pointsGap: {$subtract: ["$leadingDriver.points", "$lowestScoringDriver.points"]},
    driverContributions: {$sortArray: {
      input: "$driverContributions",
      sortBy: {points: -1, driverId: 1}
    }}
  }},
  {$project: {
    _id: 0,
    season: "$_id.season",
    constructorId: "$_id.constructor",
    constructorName: "$constructorInfo.name",
    teamPoints: {$round: ["$teamPoints", 1]},
    teamStarts: 1,
    participatingDrivers: 1,
    leadingDriverId: "$leadingDriver.driverId",
    leadingDriverName: "$leadingDriverInfo.name",
    leadingDriverPoints: {$round: ["$leadingDriver.points", 1]},
    lowestScoringDriverId: "$lowestScoringDriver.driverId",
    lowestScoringDriverPoints: {$round: ["$lowestScoringDriver.points", 1]},
    leadingDriverSharePct: 1,
    pointsGap: {$round: ["$pointsGap", 1]},
    driverContributions: 1
  }},
  {$sort: {season: 1, leadingDriverSharePct: -1, constructorName: 1}}
];
showResults("BP2 Q1 — Leading Driver Points Concentration", leadingDriverConcentration);

print("\n=== END OF ASSIGNMENT 2 ===");
