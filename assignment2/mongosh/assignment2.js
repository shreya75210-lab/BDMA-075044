// Assignment 2 — F1DB 2015–2026
// Database: F1_analytics_2015-2026
// Run: mongosh "mongodb://localhost:27017/F1_analytics_2015-2026" assignment2/mongosh/assignment2.js
// Compass-ready JSON pipelines are stored in assignment2/queries/.
const f1 = db.getSiblingDB("F1_analytics_2015-2026");
const qualifying = f1.getCollection("qualifying_results");
const pitStops = f1.getCollection("pit_stops");

print("\n=== ASSIGNMENT 2 — F1DB 2015–2026 ===");
print("\n=== NINE-COLLECTION DATABASE COUNTS ===");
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

function runPipeline(title, collection, pipeline) {
  print("\n=== " + title + " ===");
  const result = collection.aggregate(pipeline, { allowDiskUse: true }).toArray();
  printjson(result);
  print("Returned documents: " + result.length);
}

// BP1 — Does qualifying position translate into a better classified race finish?
// Positive positionsGained means the driver improved relative to qualifying.
const bp1q1 = [
  { $match: { positionNumber: { $gt: 0 }, driverId: { $type: "string" }, raceId: { $type: "number" } } },
  { $lookup: {
      from: "race_results",
      let: { raceKey: "$raceId", driverKey: "$driverId" },
      pipeline: [
        { $match: { $expr: { $and: [
          { $eq: ["$raceId", "$$raceKey"] }, { $eq: ["$driverId", "$$driverKey"] }, { $gt: ["$positionNumber", 0] }
        ] } } },
        { $project: { _id: 0, raceId: 1, driverId: 1, constructorId: 1, positionNumber: 1, points: 1 } }
      ],
      as: "race"
  } },
  { $unwind: "$race" },
  { $project: {
      driverId: "$driverId", constructorId: "$race.constructorId",
      qualifyingPosition: "$positionNumber", finishPosition: "$race.positionNumber",
      positionsGained: { $subtract: ["$positionNumber", "$race.positionNumber"] },
      gpPoints: { $ifNull: ["$race.points", 0] }, isPodium: { $lte: ["$race.positionNumber", 3] }
  } },
  { $group: {
      _id: { driverId: "$driverId", constructorId: "$constructorId" },
      classifiedFinishes: { $sum: 1 }, avgQualifyingPosition: { $avg: "$qualifyingPosition" },
      avgFinishPosition: { $avg: "$finishPosition" }, avgPositionsGained: { $avg: "$positionsGained" },
      podiumFinishes: { $sum: { $cond: ["$isPodium", 1, 0] } }, gpPoints: { $sum: "$gpPoints" }
  } },
  { $match: { classifiedFinishes: { $gte: 10 } } },
  { $lookup: { from: "drivers", localField: "_id.driverId", foreignField: "id", as: "driver" } },
  { $lookup: { from: "constructors", localField: "_id.constructorId", foreignField: "id", as: "constructor" } },
  { $unwind: "$driver" }, { $unwind: "$constructor" },
  { $project: {
      _id: 0, driverId: "$_id.driverId", driverName: "$driver.name",
      constructorId: "$_id.constructorId", constructorName: "$constructor.name",
      classifiedFinishes: 1,
      avgQualifyingPosition: { $round: ["$avgQualifyingPosition", 2] },
      avgFinishPosition: { $round: ["$avgFinishPosition", 2] },
      avgPositionsGained: { $round: ["$avgPositionsGained", 2] },
      podiumFinishes: 1,
      podiumRatePct: { $round: [{ $multiply: [{ $divide: ["$podiumFinishes", "$classifiedFinishes"] }, 100] }, 2] },
      gpPoints: { $round: ["$gpPoints", 1] }
  } },
  { $sort: { avgPositionsGained: -1, classifiedFinishes: -1 } }
];
runPipeline("BP1 Q1 — Driver Qualifying-to-Race Conversion", qualifying, bp1q1);

// BP1 Q2 — Same question grouped by constructor and season (minimum five classified finishes).
const bp1q2 = [
  { $match: { positionNumber: { $gt: 0 }, driverId: { $type: "string" }, raceId: { $type: "number" } } },
  { $lookup: {
      from: "race_results",
      let: { raceKey: "$raceId", driverKey: "$driverId" },
      pipeline: [
        { $match: { $expr: { $and: [
          { $eq: ["$raceId", "$$raceKey"] }, { $eq: ["$driverId", "$$driverKey"] }, { $gt: ["$positionNumber", 0] }
        ] } } },
        { $project: { _id: 0, raceId: 1, year: 1, constructorId: 1, positionNumber: 1 } }
      ],
      as: "race"
  } },
  { $unwind: "$race" },
  { $project: {
      year: "$year", constructorId: "$race.constructorId",
      qualifyingPosition: "$positionNumber", finishPosition: "$race.positionNumber",
      positionsGained: { $subtract: ["$positionNumber", "$race.positionNumber"] },
      isPodium: { $lte: ["$race.positionNumber", 3] }
  } },
  { $group: {
      _id: { year: "$year", constructorId: "$constructorId" },
      classifiedFinishes: { $sum: 1 }, avgQualifyingPosition: { $avg: "$qualifyingPosition" },
      avgFinishPosition: { $avg: "$finishPosition" }, avgPositionsGained: { $avg: "$positionsGained" },
      podiums: { $sum: { $cond: ["$isPodium", 1, 0] } }
  } },
  { $match: { classifiedFinishes: { $gte: 5 } } },
  { $lookup: { from: "constructors", localField: "_id.constructorId", foreignField: "id", as: "constructor" } },
  { $unwind: "$constructor" },
  { $project: {
      _id: 0, year: "$_id.year", constructorId: "$_id.constructorId", constructorName: "$constructor.name",
      classifiedFinishes: 1,
      avgQualifyingPosition: { $round: ["$avgQualifyingPosition", 2] },
      avgFinishPosition: { $round: ["$avgFinishPosition", 2] },
      avgPositionsGained: { $round: ["$avgPositionsGained", 2] },
      podiums: 1,
      podiumConversionPct: { $round: [{ $multiply: [{ $divide: ["$podiums", "$classifiedFinishes"] }, 100] }, 2] }
  } },
  { $sort: { year: 1, avgPositionsGained: -1 } }
];
runPipeline("BP1 Q2 — Constructor-Season Qualifying Conversion", qualifying, bp1q2);

// BP2 — How do pit-stop service patterns vary by circuit type and location?
const bp2q1 = [
  { $match: { timeMillis: { $gt: 0 }, raceId: { $type: "number" }, constructorId: { $type: "string" } } },
  { $lookup: { from: "races", localField: "raceId", foreignField: "id", as: "race" } },
  { $unwind: "$race" },
  { $group: {
      _id: { circuitType: { $ifNull: ["$race.circuitType", "Unknown"] }, constructorId: "$constructorId" },
      pitStopCount: { $sum: 1 }, raceIds: { $addToSet: "$raceId" }, driverIds: { $addToSet: "$driverId" },
      avgDurationMillis: { $avg: "$timeMillis" }, maxDurationMillis: { $max: "$timeMillis" },
      over30Seconds: { $sum: { $cond: [{ $gt: ["$timeMillis", 30000] }, 1, 0] } }
  } },
  { $match: { pitStopCount: { $gte: 30 } } },
  { $lookup: { from: "constructors", localField: "_id.constructorId", foreignField: "id", as: "constructor" } },
  { $unwind: "$constructor" },
  { $project: {
      _id: 0, circuitType: "$_id.circuitType", constructorId: "$_id.constructorId",
      constructorName: "$constructor.name", pitStopCount: 1,
      racesWithPitStop: { $size: "$raceIds" }, drivers: { $size: "$driverIds" },
      stopsPerRace: { $round: [{ $divide: ["$pitStopCount", { $size: "$raceIds" }] }, 2] },
      averageStopSeconds: { $round: [{ $divide: ["$avgDurationMillis", 1000] }, 3] },
      longestStopSeconds: { $round: [{ $divide: ["$maxDurationMillis", 1000] }, 3] },
      stopsOver30Seconds: "$over30Seconds"
  } },
  { $sort: { circuitType: 1, averageStopSeconds: 1, pitStopCount: -1 } }
];
runPipeline("BP2 Q1 — Pit-Stop Service by Circuit Type and Constructor", pitStops, bp2q1);

// BP2 Q2 — Circuit-level pit-stop operating profile (minimum 50 recorded stops).
const bp2q2 = [
  { $match: { timeMillis: { $gt: 0 }, raceId: { $type: "number" } } },
  { $lookup: { from: "races", localField: "raceId", foreignField: "id", as: "race" } },
  { $unwind: "$race" },
  { $lookup: { from: "circuits", localField: "race.circuitId", foreignField: "id", as: "circuit" } },
  { $unwind: "$circuit" },
  { $group: {
      _id: { circuitId: "$race.circuitId", circuitName: "$circuit.name", circuitType: "$race.circuitType" },
      pitStopCount: { $sum: 1 }, raceIds: { $addToSet: "$raceId" }, driverIds: { $addToSet: "$driverId" },
      avgDurationMillis: { $avg: "$timeMillis" }, maxDurationMillis: { $max: "$timeMillis" },
      over30Seconds: { $sum: { $cond: [{ $gt: ["$timeMillis", 30000] }, 1, 0] } }
  } },
  { $match: { pitStopCount: { $gte: 50 } } },
  { $project: {
      _id: 0, circuitId: "$_id.circuitId", circuitName: "$_id.circuitName", circuitType: "$_id.circuitType",
      pitStopCount: 1, racesInSample: { $size: "$raceIds" }, driversInSample: { $size: "$driverIds" },
      stopsPerRace: { $round: [{ $divide: ["$pitStopCount", { $size: "$raceIds" }] }, 2] },
      averageStopSeconds: { $round: [{ $divide: ["$avgDurationMillis", 1000] }, 3] },
      longestStopSeconds: { $round: [{ $divide: ["$maxDurationMillis", 1000] }, 3] },
      stopsOver30Seconds: "$over30Seconds"
  } },
  { $sort: { averageStopSeconds: 1, pitStopCount: -1 } }
];
runPipeline("BP2 Q2 — Pit-Stop Service by Circuit", pitStops, bp2q2);

print("\n=== END ASSIGNMENT 2 ===");
