import express from "express";
import { S3 } from "aws-sdk";
import dotenv from "dotenv";

dotenv.config();

const app = express();

const s3 = new S3({
  accessKeyId: process.env.R2_ACCESS_KEY_ID,
  secretAccessKey: process.env.R2_SECRET_ACCESS_KEY,
  endpoint: process.env.R2_ENDPOINT,
  region: "auto",
  signatureVersion: "v4",
});

app.use(async (req, res) => {
  try {
    const host = req.hostname; 
    const projectId = host.split(".")[0];

    let filePath = req.path === "/" ? "index.html" : req.path.slice(1);

    const objectKey = `${projectId}/dist/${filePath}`;

    const object = await s3.getObject({
      Bucket: process.env.R2_BUCKET_NAME,
      Key: objectKey,
    }).promise();

    if (req.headers["if-none-match"] === object.ETag) {
      return res.status(304).end();
    }
    res.setHeader("Content-Type", object.ContentType);
    res.setHeader("ETag", object.ETag);
    res.setHeader("Last-Modified", object.LastModified.toUTCString());

    // Cache strategy (Vercel-like)
    if (filePath.endsWith(".html")) {
      res.setHeader("Cache-Control", "no-cache");
    } else {
      res.setHeader("Cache-Control", "public, max-age=31536000, immutable");
    }

    res.send(object.Body);
  } catch (err) {
    console.error("File not found:", err.code);
    res.status(404).send("Not Found");
  }
});

app.listen(3000, () => {
  console.log("🚀 Server started on port 3000");
});
